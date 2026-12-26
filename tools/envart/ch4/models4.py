#!/usr/bin/env python3
"""第四章自己的模型 → $OUT/own_models.bin（格式同 veg.py 的 models.bin）。房子在 arch4.py，这里是植物、道具、机器人；原点都在落脚点，y 向上。先跑 ../veg.py 和 tiles4.py。"""
import io, contextlib, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()): from arch4 import *
OUT=os.environ.get('OUT','/home/claude/w4')
def glow_(b,k):
  for j in range(1,k+1): c=np.array(b.c[-j]); c[:,2]=1.; b.c[-j]=c   # 最后加的 k 块自己发暖光
dirv=lambda a:V(np.cos(a),0,np.sin(a))
# ---------------------------------------------------------------- 植物
def monst(seed,n=11,L=1.05,h=.75):
  r=rg(seed); b=B()
  for k in range(n):
    a=k*2.4+r.uniform(-.3,.3); d=dirv(a); H=h*r.uniform(.45,1.25)*(1.25-.5*k/n); R=r.uniform(.18,.5); tip=d*R+V(0,H,0); u,v=sw(LEAFM); tube(b,curve([d[0]*.05,-.05,d[2]*.05],d*R*.3+V(0,H*.8,0),tip,3),[.022,.018,.012],3,(u,v,u,v),wind=V(0,.15,.4),ao=V(.4,.55,.7))
    l=L*r.uniform(.55,1.0); strip(b,tip,dirv(a+r.uniform(-.3,.3)),l,l*.95,MON,up=.30,droop=.95,seg=3,ao=(.62,1.),wind=.45,rnd=r.random(),fold=.10)
  return b
def banan(seed,H=2.6,n=9,L=2.3):
  r=rg(seed); b=B(); u,v=sw(59); tube(b,curve([0,-.2,0],[.05,H*.5,.02],[.15,H,.05],6),np.linspace(.20,.10,6),9,(*sw(LEAFL),*sw(LEAFL)),ao=V(.45,.62,.7,.75,.8,.85),flare=.2)
  for k in range(4): h=H*(.18+.2*k); tube(b,[[.02+.05*k,h-.05,0],[.03+.05*k,h+.03,0]],[.2-.02*k,.19-.02*k],9,(*sw(MOSS),*sw(MOSS)),ao=V(.6,.6))
  for k in range(n):
    a=k*2.399+r.uniform(-.2,.2); t=k/(n-1); o=V(.15,H-.05,.05)+dirv(a)*.08; up=1.35-.95*t; l=L*r.uniform(.8,1.08)*(1-.25*abs(t-.5)); pt=o+dirv(a)*.25*(1-.4*(1-t))+V(0,.35*up,0); tube(b,[o-V(0,.3,0),o,pt],[.05,.045,.03],5,(*sw(LEAFL),*sw(LEAFL)),wind=V(0,.05,.15),ao=V(.6,.7,.8)); strip(b,pt,dirv(a),l,l*.36,BAN,up=up,droop=1.05+.35*t,seg=5,ao=(.6,1.),wind=.7,rnd=r.random(),fold=.22)
  # 一串香蕉
  p=curve([.2,H-.1,.1],[.75,H+.25,.35],[.92,H-.20,.44],6); pipe(b,p,.040,LEAFM,6); t_=p[-1]; pipe(b,[t_+V(0,.03,0),t_-V(0,.36,0),t_-V(0,.72,0)],.040,LEAFM,6); blob(b,t_-V(0,.80,0),(.075,.13,.075),PDEEP,1,8,6)   # 一根果轴往下垂，三层香蕉一圈圈长在轴上、往上翘，底下一个紫花苞
  for k in range(3):
    R_=.13-.012*k; y_=-.12-.19*k
    for j in range(6): a=(j+.5*(k%2))*2*np.pi/6; e=V(np.cos(a),0,np.sin(a)); c=t_+V(0,y_,0); tube(b,[c+e*.03,c+e*R_*1.1+V(0,-.02,0),c+e*R_*1.25+V(0,.10,0),c+e*R_*1.05+V(0,.21,0)],[.020,.042,.040,.008],5,(*sw(YEL),*sw(YEL)),ao=V(.55,.8,1.,.8))
  return b
def palm(seed,H=5.4,n=17,L=2.7):
  r=rg(seed); b=B(); lx=r.uniform(-.5,.5); tp=curve([0,-.3,0],[lx*.2,H*.5,0],[lx,H,.2],10); tube(b,tp,np.linspace(.24,.13,10),7,BARK,ao=np.linspace(.55,.8,10),flare=.35)
  for k in range(1,14): t=k/14*9; i=int(t); c=tp[i]*(1-t+i)+tp[min(i+1,9)]*(t-i); ring(b,c,.235-.0085*k,.02,m=6,sw_=4)
  for k in range(n):
    a=k*2.399+r.uniform(-.15,.15); t=k/(n-1); up=1.25-1.35*t; strip(b,tp[-1]+V(0,.05,0),dirv(a),L*r.uniform(.85,1.05),L*.34,PAL,up=up,droop=1.15+.5*t,seg=5,ao=(.45,1.),wind=.75,rnd=r.random(),fold=.35)
  for k in range(6): a=k*1.05; blob(b,tp[-1]+V(np.cos(a)*.16,-.12,np.sin(a)*.16),(.09,.10,.09),2,1,8,6)
  return b
def tfern(seed,H=1.7,n=15,L=1.75):
  r=rg(seed); b=B(); tp=curve([0,-.2,0],[.1,H*.5,0],[.05,H,.1],7); tube(b,tp,V(.22,.17,.15,.14,.14,.15,.13),6,BARK,ao=np.linspace(.4,.62,7),flare=.3)
  for ringk,(m,up,l) in enumerate(((n,.95,1.),(n//2,1.5,.72))):
    for k in range(m): a=k*2*np.pi/m+ringk*.3+r.uniform(-.1,.1); strip(b,tp[-1],dirv(a),L*l*r.uniform(.88,1.08),L*.36*l,FE,up=up,droop=1.5,seg=5,ao=(.4,1.),wind=.6,rnd=r.random(),fold=.2)
  for k in range(3): a=k*2.1+.5; q=curve(tp[-1],tp[-1]+V(0,.45,0),tp[-1]+dirv(a)*.12+V(0,.62,0),4); pipe(b,q,.022,LEAFM,3); ring(b,q[-1],.05,.018,m=5,sw_=LEAFL)
  return b
STR=[990,640,860,1000,560,920,740,980]
def strand(b,o,d,L,s,rnd,sway=.0,w=1.,top=0.):
  """一根垂藤：图集里八根柳条中的第 s 根；d = 横向，sway = 往外荡一点"""
  u0=(52+58*s-31)/2048; u1=(52+58*s+31)/2048; vl=min(1.,L/3.0)*STR[s]/2048; W=62/STR[s]*min(L,3.0)*w*.62; o=V(*o); d=V(*d); n_=nz(V(-d[2],.25,d[0])); P=[];U=[];C=[]
  um=(u0+u1)/2; hw=(u1-u0)/2
  for t,q in((0,1.),(.4,1.),(.84,.86),(1,.10)): c=o+n_*sway*t*t-V(0,L*t,0); P+=[c-d*W*q,c+d*W*q]; v_=.25+STR[s]/2048-vl+vl*t; U+=[(um-hw*q,v_),(um+hw*q,v_)]; C+=[[top or (.92-.24*t),.06+.8*t,rnd,1]]*2
  b.add(np.array(P),nz(n_+V(0,.6,0)),U,C,[[0,2,1],[1,2,3],[2,4,3],[3,4,5],[4,6,5],[5,6,7]])
def hang(seed,n=11,L=3.4,w=1.):
  """从骨架上垂下来的一丛藤：挂点在原点，往下长；长短参差，细细的一根一根"""
  r=rg(seed); b=B()
  for k in range(n):
    a=r.random()*np.pi; x=(k-(n-1)/2)/n*1.5*w+r.normal(0,.08); l=L*(1-.62*abs(2*k/(n-1)-1)**1.3)*r.uniform(.45,1.08); strand(b,(x,r.uniform(-.05,.05),r.normal(0,.16)),dirv(a),l,int(r.integers(8)),r.random(),r.uniform(-.2,.2),r.uniform(1.0,1.5),top=r.uniform(.56,.80))
  for k in range(6): x=(k-2.5)*.26*w; a=r.random()*6.28; card(b,V(x,r.uniform(-.12,.06),r.normal(0,.10)),nz(dirv(a)+V(0,.6,0)),[0,1,.01],.5,.5,(FB if k%3==0 else BU)[0],nz(dirv(a)+V(0,.9,0)),[.95,.2,r.random(),1],.08)
  return b
def garl(seed,L=3.9,sag=.55):
  """挂在两根柱子之间的一条花藤：沿 x，原点在正中的挂点高度"""
  r=rg(seed); b=B(); f=lambda t:V((t-.5)*L,-sag*4*t*(1-t),0); u,v=sw(14); tube(b,[f(t) for t in np.linspace(0,1,6)],np.full(6,.022),3,(u,v,u,v))
  for k in range(15): t=(k+.5)/15; a=r.uniform(-1,1); n_=nz(V(r.normal(0,.3),.35+.4*a,1 if k%2 else -1)); card(b,f(t)+n_*.05,n_,[r.normal(0,.4),1,0],r.uniform(.26,.44),r.uniform(.26,.44),FB[0] if k%5==1 else IVY,nz(n_+V(0,.7,0)),[.92,.12,r.random(),1],.05)
  for k in range(9): t=(k+.6)/9.4; strand(b,f(t),(1,0,0),.12+.16*(r.uniform(.35,1.2)-.35),int(r.integers(8)),r.random(),.05,1.3)
  return b
def monF(seed):
  """远处的龟背竹：六片平叶"""
  r=rg(seed); b=B()
  for k in range(6): a=k*1.05+r.uniform(-.2,.2); d=dirv(a); strip(b,d*.25+V(0,.55+.25*(k%2),0),d,.85,.85,MON,up=.25,droop=.9,seg=1,ao=(.6,1.),wind=.3,rnd=r.random(),fold=.05)
  return b
IVY=OA[1]   # 图集这一格是一簇心形大叶
def ivyw(seed,W=1.1,H=2.0,n=17):
  """贴着墙爬的一片藤：墙面是 z=0，叶子朝 +z。整片有自己的轮廓——墙脚厚、叶子大，往上越来越薄、越小，梢上伸出两三根细蔓"""
  r=rg(seed); b=B(); u,v=sw(LEAFM); pk=r.uniform(-.25,.25)*W; top=lambda x:H*(.50+.42*np.exp(-((x-pk)/(W*.42))**2)+.12*np.sin(x*5.3+seed))*(1-.55*(abs(x)/W)**2.2)
  for k in range(int(26*W*H/2.2)):
    x=r.uniform(-1,1)**1*W*.92; h=top(x); y=h*r.random()**1.25; q=y/max(h,.1); s=(.74-.40*q)*r.uniform(.70,1.25); n_=nz(V(np.sign(x)*.25*abs(x)/W+r.normal(0,.15),.35+r.normal(0,.12),1)); s*=r.choice([.66,1.,1.,1.30]); card(b,V(x,y+.05,.05+.20*(1-q)*r.random()),n_,[r.normal(0,.3),1,0],s,s,IVY if k%9 else FB[0],nz(V(x*.5,.45+.4*q,1)),[(.40+.52*q)*r.uniform(.88,1.10),.10,r.random(),1],0)
  for k in range(3):
    x=pk+(k-1)*W*.42+r.normal(0,.05); h=top(x); P=smooth([V(x,h*.55,.05),V(x+r.normal(0,.05),h*.95,.06),V(x+r.normal(0,.14),h*1.12+.06,.05),V(x+r.normal(0,.22),h*1.24+.12,.05)],4); tube(b,P,np.linspace(.014,.004,len(P)),3,(u,v,u,v),ao=np.full(len(P),.6))
    for q in range(4): p=P[4+q*2]; card(b,p+V((-1)**q*.07,0,.03),(0,.2,1),[(-1)**q*.8,1,0],.30-.03*q,.30-.03*q,IVY,(0,.5,1),[.95,.14,r.random(),1],0)
  for k in range(int(3*W)): x=r.uniform(-.8,.8)*W; y=top(x)*r.uniform(.45,.85); strand(b,V(x,y,.16),(1,0,0),min(y-.05,r.uniform(.45,1.0)),int(r.integers(8)),r.random(),.05,2.3,top=r.uniform(.70,.92))
  return b
def vcol(seed,H=4.6):
  """绕着柱子往上爬的藤"""
  r=rg(seed); b=B(); P=[];R_=.30
  for k in range(31): t=k/30; a=t*11+seed; P.append([np.cos(a)*R_*(1-.3*t),H*t-.1,np.sin(a)*R_*(1-.3*t)])
  u,v=sw(14); tube(b,P,np.linspace(.04,.014,31),4,(u,v,u,v),ao=np.full(31,.7))
  for k in range(26): q=r.random()**1.4; p=V(*P[int(q*30.9)]); n_=nz(V(p[0],.12,p[2])); s_=(.86-.50*q)*r.uniform(.75,1.2); card(b,p+n_*.10,nz(n_+r.normal(0,.2,3)),[0,1,.01],s_,s_,FB[0] if r.random()<.14 else IVY,nz(n_+V(0,.5,0)),[.55+.40*q,.15,r.random(),1],.08)
  return b
def hibis(seed,k0=0,s=1.):
  import tree4 as T4; r=rg(seed); q=T4.bush4(seed,BU,s)
  for k in range(13): a=k*.7+r.random(); e=r.uniform(.2,1.2); n_=V(np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)); hibi(q,(V(0,.30,0)+n_*V(.68,.60,.68))*s,n_,r.uniform(.15,.21),k0 if r.random()<.8 else 3,r.random())
  return q
def terra(b,r0,h,o=(0,0,0),s=TERRA):
  lathe(b,[(r0*.62,0),(r0*.66,.02),(r0*.90,h*.78),(r0*1.02,h*.80),(r0*1.04,h),(r0*.92,h),(r0*.90,h*.9)],14,s,o=o); disc(b,V(*o)+V(0,h*.90,0),(0,1,0),r0*.9,SOIL,14,.8)
def repuff(m,s):
  """朝镜头的叶团（见 tree4.puff）缩放后要重新记大小；转动不影响它，所以方片一直摆正"""
  a=np.round(m['c'][:,3]*255); g=(a>231)&(a<253); k=(a>133)&(a<167)
  if not (g|k).any(): return m
  m=dict(m,c=m['c'].copy(),pf=(g|k).copy(),ps=pz(~g,np.where(g,a-232,a-134))*s,pg=g); return m
def merge(q,m,s=1.,o=(0,0,0),ry=0.):
  m=repuff(m.out() if isinstance(m,B) else m,s); c,t=np.cos(ry),np.sin(ry); M=np.array([[c,0,t],[0,1,0],[-t,0,c]]); p_=m['p']*s@M.T+V(*o)
  if 'pf' in m:
    i=np.where(m['pf'])[0].reshape(-1,4); c_=p_[i].mean(1); gg=m['pg'][i[:,0]]; z=m['ps'][i[:,0]]; qn=pq(~gg,z); z=pz(~gg,qn); m['c'][i,3]=pa(~gg,qn)[:,None]
    for j,(x,y) in enumerate(((-1,1),(1,1),(1,-1),(-1,-1))): p_[i[:,j]]=c_+np.stack([x*z/2,0*z,y*z/2],1)
  q.p.append(p_); q.n.append(m['n']@M.T); q.u.append(m['u']); q.c.append(m['c']); q.i.append(m['i']+q.k); q.k+=len(m['p']); return q
def potA(): b=B(); terra(b,.34,.52); merge(b,hibis(11,0,.62),1.,(0,.42,0)); return b
def potB(): b=B(); terra(b,.40,.44,s=TERRAL); merge(b,monst(12,8,.62,.55),1.,(0,.40,0)); return b
def potC():
  b=B(); terra(b,.24,.34); r=rg(8)
  for k in range(9): a=k*.7; blade(b,[np.cos(a)*.05,.3,np.sin(a)*.05],dirv(a),r.uniform(.4,.75),.07,r.uniform(.2,.7),3,sw(LEAFM if k%2 else LEAFL),.6,1.05,r.random(),wind=.3)
  for k in range(4): a=k*1.6+.4; p=dirv(a)*.16+V(0,.72+.08*k,0); pipe(b,[[p[0]*.3,.3,p[2]*.3],p],.012,LEAFM,4); hibi(b,p,nz(dirv(a)+V(0,.6,0)),.24,2,r.random())
  return b
def basket():
  """吊篮：挂点在原点，篮子在下面 1.3 米"""
  b=B(); r=rg(14); y=-1.35; lathe(b,[(.06,y-.26),(.26,y-.18),(.36,y),(.38,y+.03)],14,57-0,ao=.8); lathe(b,[(.36,y+.02),(.40,y+.05),(.36,y+.08)],14,2)
  for k in range(3): a=k*2.09; rope(b,dirv(a)*.36+V(0,y+.05,0),V(0,-.05,0),0,.010)
  for k in range(9): a=k*.7; card(b,dirv(a)*.26+V(0,y+.16,0),nz(dirv(a)+V(0,.8,0)),[0,1,.01],.6,.6,(FB if k%2 else BU)[0],nz(dirv(a)+V(0,1,0)),[.95,.2,r.random(),1],.08)
  for k in range(15): a=k*.42+r.uniform(-.1,.1); d=dirv(a); strand(b,d*.37+V(0,y+.10,0),V(-d[2],0,d[0]),r.uniform(.45,1.5),int(r.integers(8)),r.random(),-.12,1.5)
  for k in range(5): a=k*1.26+.6; hibi(b,dirv(a)*.40+V(0,y+.20,0),nz(dirv(a)+V(0,.6,0)),.24,k%3,r.random())
  return b
def citrus():
  b=B(); r=rg(8); 
  for x in(-1,1): boxc(b,(x*.38,.28,0),(.06,.56,.82),WOOD,m=.8); boxc(b,(0,.28,x*.38),(.82,.56,.06),WOOD,m=.8)
  for x in(-1,1): [bar(b,(x*.41,-.02,z*.41),(x*.41,.66,z*.41),.09,s=VERD) or blob(b,(x*.41,.72,z*.41),(.06,.07,.06),BRASS,1,8,6) for z in(-1,1)]
  quad(b,[V(-.36,.5,.36),V(.36,.5,.36),V(.36,.5,-.36),V(-.36,.5,-.36)],V(0,1,0),None,SOIL,.8); tube(b,[[0,.45,0],[.03,1.0,0],[0,1.6,0],[0,2.2,0]],[.06,.05,.045,.03],7,BARK,ao=V(.6,.6,.5,.4)); __import__('tree4').puff(b,[([0,2.1,0],.62),([.32,1.95,.2],.42),([-.3,2.0,-.2],.44),([.05,2.45,.1],.42)],34,OA[:1],.62,[0,2.1,0],1.4,2.9,r,flat=1.,wind=.35,core=True)
  for k in range(15):                                                       # 果子贴着叶团表面，带一小截果柄
    bc,br=[((0,2.1,0),.62),((.32,1.95,.2),.42),((-.3,2.0,-.2),.44),((.05,2.45,.1),.42)][k%4]; a=k*2.399+.4; d=V(np.cos(a),r.uniform(-.55,.35),np.sin(a)); d=nz(d); c=V(*bc)+d*br*.70; blob(b,c,(.088,.085,.088),ORG if k%4 else YEL,1,8,6); rod(b,c+V(0,.06,0),c+V(-d[0]*.06,.15,-d[2]*.06),.010,LEAFM,4,caps=False)
  return b
def crot(seed,n=9):
  """彩叶木：玫红和紫的大叶子，一丛"""
  r=rg(seed); b=B(); CR=CELL(2,0)
  for k in range(n):
    a=k*2.399; q=.16+.30*(k/n)**.7; y=.62-.30*(k/n)+r.uniform(-.05,.08); n_=nz(V(np.cos(a)*q*2.2,.75-.5*k/n,np.sin(a)*q*2.2)); card(b,(np.cos(a)*q,y,np.sin(a)*q),n_,[r.normal(0,.3),1,.1],r.uniform(.62,.82),r.uniform(.62,.82),CR,nz(n_+V(0,.5,0)),lambda P:np.stack([np.clip(.45+.75*P[:,1],.4,1),np.full(len(P),.25),np.full(len(P),r.random()),np.full(len(P),.7)],1),.10)
  for k in range(3): tube(b,[[0,-.05,0],[np.cos(k*2.1)*.12,.45,np.sin(k*2.1)*.12]],[.03,.02],4,BARK)
  return b
def boug(seed,W=1.5,H=2.4,n=22):
  """三角梅：几根枝条从上面拱下来，枝条上一簇簇花、花之间是叶子"""
  r=rg(seed); b=B(); u,v=sw(4)
  for k in range(max(3,n//6)):
    x0=r.normal(0,.22*W); x1=x0+r.choice([-1,1])*r.uniform(.25,.7)*W*.6; P=smooth([[x0*.4,-.05 if k%2 else H*.2,.05],[x0,H*.55,.10],[(x0+x1)/2,H*r.uniform(.86,1.),.22],[x1,H*r.uniform(.45,.75),.32],[x1*1.12,H*r.uniform(.12,.4),.30]],4); tube(b,P,np.linspace(.028,.008,len(P)),4,(u,v,u,v),ao=np.full(len(P),.75))
    for i,p in enumerate(P[3:]):
      t=i/(len(P)-4); m=3 if t>.3 else 1
      for c in range(m):
        pk=(i*7+c*3+k)%5<3 and t>.18; s_=r.choice([.18,.26,.36,.48])*r.uniform(.85,1.15) if pk else r.uniform(.26,.52); n_=nz(V(r.normal(0,.4),.30+r.normal(0,.3),1)); card(b,p+V(r.normal(0,.10),r.normal(0,.09),r.uniform(.02,.12)),n_,[r.normal(0,.9),1,0],s_,s_,CELL(2,3) if pk else BU[0],nz(V(p[0]*.3,.6,1)),[.74+.26*(p[1]/H),.14,r.random(),.7 if pk else 1],.06)
  return b
def cactus(b,o,h,r0,ribs=10,s=60,fl=True,seed=0):
  """一根有棱的仙人柱：棱用正反面深浅做出来"""
  o=V(*o); prof=[(.0,.55),(.12,.85),(.45,1.),(.75,.94),(.93,.62),(1.,.10)]; m=ribs*2; P=[];N_=[];C=[];I=[]
  for i,(t,q) in enumerate(prof):
    for j in range(m+1): a=j*2*np.pi/m; k=1. if j%2==0 else .80; P.append(o+V(np.cos(a)*r0*q*k,h*t,np.sin(a)*r0*q*k)); N_.append(V(np.cos(a),(.2 if i<4 else 1.2),np.sin(a))); C.append([1. if j%2==0 else .62,0,.5,0])
  [I.extend([[i*(m+1)+j,(i+1)*(m+1)+j,i*(m+1)+j+1],[i*(m+1)+j+1,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1]]) for i in range(len(prof)-1) for j in range(m)]; b.add(P,nz(np.array(N_)),np.tile(sw(s),(len(P),1)),C,I); r=rg(seed)
  for i in(1,2,3,4):
    for j in range(0,m,2): a=j*2*np.pi/m; t,q=prof[i]; p=o+V(np.cos(a)*r0*q*1.02,h*t,np.sin(a)*r0*q*1.02); d=V(np.cos(a),.3,np.sin(a)); u=V(-np.sin(a),0,np.cos(a)); b.add([p-u*.012,p+u*.012,p+d*.07],d,np.tile(sw(WHITE),(3,1)),[1,0,.5,0],[[0,1,2],[0,2,1]])
  if fl: [hibi(b,o+V(np.cos(k*2.1)*r0*.25,h*1.02,np.sin(k*2.1)*r0*.25),nz(V(np.cos(k*2.1)*.5,1,np.sin(k*2.1)*.5)),r0*.95,k%3,r.random()) for k in range(3)]
def cactA():
  b=B(); terra(b,.36,.46,s=TERRAL); cactus(b,(0,.40,0),1.45,.20,9,seed=1); cactus(b,(.24,.40,.10),.62,.12,8,seed=2); cactus(b,(-.20,.40,.14),.42,.13,8,s=MOSS,seed=3); return b
def cactB():
  b=B(); terra(b,.40,.36,s=TERRA); cactus(b,(0,.30,0),.52,.27,12,seed=4); cactus(b,(.26,.30,.16),.26,.12,9,s=LEAFL,seed=5); cactus(b,(-.24,.30,.14),.30,.11,9,seed=6)
  for k in range(7): a=k*.9; blade(b,[-.06+np.cos(a)*.03,.30,-.26+np.sin(a)*.03],dirv(a),.34,.09,.45,2,sw(VERD),.7,1.,.5,wind=.02)
  return b
def pitch(seed):
  """猪笼草：几片长叶子，叶尖吊着红绿的小罐子；挂点在原点"""
  r=rg(seed); b=B()
  for k in range(7): a=k*.9+r.uniform(-.2,.2); d=dirv(a); strip(b,d*.05,d,.62,.20,BAN,up=.45,droop=1.3,seg=3,ao=(.6,1.),wind=.3,rnd=r.random(),fold=.12)
  for k in range(6):
    a=k*1.05+.3; d=dirv(a); p=d*(.48+.1*(k%2)); y=-.18-.16*(k%3); pipe(b,smooth([d*.40+V(0,.02,0),p+V(0,-.02,0),p*1.06+V(0,y-.34,0),p+V(0,y-.30,0)],3),.008,LEAFM,4); o=p+V(0,y-.30,0)
    lathe(b,[(.02,.0),(.085,.05),(.10,.14),(.075,.24),(.085,.28)],10,PDEEP if k%2 else LEAFL,o=o); lathe(b,[(.085,.28),(.105,.295),(.085,.31),(.06,.29)],10,RED if k%2==0 else YEL,o=o); disc(b,o+V(-d[0]*.07,.36,-d[2]*.07),nz(V(d[0]*.6,1,d[2]*.6)),.085,LEAFM if k%2==0 else PINK,9)
  return b
def lant4():
  """挂着的铜提灯：挂点在原点，灯在下面 1 米；玻璃自己发暖光"""
  b=B(); rope(b,(0,0,0),(0,-.72,0),0,.012); lantern(b,(0,-1.02,0),1.5); return b
def litter(seed):
  """地上的落叶：一片片真叶子的形状（尖头、中脉、边上翘），颜色是枯褐、赭黄，偶尔一片还绿着"""
  r=rg(seed); b=B()
  for k in range(9):
    a=r.random()*6.28; q=.9*np.sqrt(r.random()) if k%3 else .25*r.random(); L=r.uniform(.13,.24)*.70; w=L*r.uniform(.24,.36); c=V(np.cos(a)*q,.012+.02*r.random(),np.sin(a)*q); e=dirv(r.random()*6.28); sd=V(-e[2],0,e[0]); bend=r.uniform(-.25,.25); cu=r.uniform(.10,.34); s0,s1=[(BRASSD,CLOTH),(BRICK,TERRA),(CLOTH,CLOTHL),(BRASSD,ORG),(SOIL,BRASSD),(MOSS,LEAFM)][int(r.choice(6,p=[.26,.20,.22,.12,.14,.06]))]; f=lambda t:c+e*L*(t-.5)+sd*bend*L*t*t
    T=[0,.22,.48,.76,1.]; W_=[.02,.82,1.,.56,.0]
    for g in(-1,1):
      P=[];I=[]
      for t,ww in zip(T,W_): m=f(t); P+=[m,m+sd*g*w*ww+V(0,cu*w*ww+.25*cu*L*(t-.5)**2*4,0)]
      for n_ in range(4): I+=[[2*n_,2*n_+2,2*n_+1],[2*n_+1,2*n_+2,2*n_+3]] if g<0 else [[2*n_,2*n_+1,2*n_+2],[2*n_+1,2*n_+3,2*n_+2]]
      P=np.array(P); k_=.80 if g<0 else 1.; b.add(P,nz(V(0,1,0)-sd*g*cu*.6),np.tile(sw(s1),(10,1)),np.tile([[.74*k_,0,.5,0],[k_,0,.5,0]],(5,1)),I)
    b.add([f(0)-e*.35*L-sd*.004,f(0)-e*.35*L+sd*.004,f(.1)+sd*.005,f(.1)-sd*.005],(0,1,0),np.tile(sw(SOIL),(4,1)),[1,0,.5,0],[[0,1,2],[0,2,3]])
  return b
def debris(seed):
  """塌下来的一堆：断铁梁、碎玻璃、破花盆"""
  r=rg(seed); b=B()
  for k in range(4): a=r.random()*3.1; p=V(r.normal(0,.4),.08+.10*k,r.normal(0,.4)); d=V(np.cos(a),r.uniform(-.05,.22),np.sin(a))*r.uniform(.6,1.4); bar(b,p-d,p+d,.13,.16)
  for k in range(3): a=r.random()*6.28; q=r.uniform(.5,1.1); o=V(np.cos(a)*q,0,np.sin(a)*q); lathe(b,[(.16,-.02),(.20,.16),(.24,.17),(.24,.22),(.19,.22)],9,TERRA,o=o) if k==0 else [b.add([o+V(*r.normal(0,.12,3))*[1,.3,1] for _ in range(3)],(0,1,0),np.tile(sw(TERRA),(3,1)),[.85,0,.5,0],[[0,1,2],[0,2,1]]) for _ in range(3)]
  for k in range(12): a=r.random()*6.28; q=r.uniform(.2,1.4); c=V(np.cos(a)*q,.03,np.sin(a)*q); T=[c+dirv(a+j*2.1+r.normal(0,.3))*r.uniform(.08,.22)+V(0,r.uniform(0,.06),0) for j in range(3)]; b.add(T,(0,1,0),np.tile(sw(VERDD),(3,1)),[.9,0,.5,0],[[0,1,2],[0,2,1]])
  return b
def lotus4(b,o,R_,seed=0):
  """一朵小睡莲：三圈尖花瓣，黄花心"""
  for q,(n,L,up,c0,c1) in enumerate(((9,1.,.45,PINK,PLIGHT),(8,.82,.95,PLIGHT,WHITE),(6,.58,1.7,PLIGHT,WHITE))):
    for k in range(n):
      d=dirv(k*2*np.pi/n+q*.35); sd=V(-d[2],0,d[0]); f=lambda t:V(*o)+d*R_*L*t*(1-.1*t)+V(0,R_*L*up*t*t*.75+.01*q,0); P=[f(.08),f(.5)-sd*R_*.17,f(.5)+sd*R_*.17,f(1.)]; b.add(P,nz(V(0,1,0)+d*.2),[sw(c0),sw(c1),sw(c1),sw(c1)],[[.85,0,.5,0],[1.05,0,.5,0],[1.05,0,.5,0],[1.1,0,.5,0]],[[0,1,2],[1,3,2],[0,2,1],[1,2,3]])
  blob(b,V(*o)+V(0,.035,0),(R_*.22,R_*.16,R_*.22),YEL,1,10,6)
def lily_(seed):
  b=glily(seed); 
  if seed%2==0: [lotus4(b,V(.16,.03,.10),.20,r_) for r_ in(0,)]
  return b
def glily(seed):
  """水里的睡莲叶：一边有个缺口，中间深、边上亮，边微微翘，叶脉从缺口尖上散开"""
  r=rg(seed); b=B(); m=30
  for x,z,R_,a0 in((0,0,.58,.4),(.92,.42,.40,2.2),(-.66,.70,.34,4.1),(.35,-.80,.27,5.2)):
    g=.26; T=a0+g+(np.arange(m+1)/m)*(2*np.pi-2*g); wv=1+.035*np.sin(T*5+seed)+.02*np.sin(T*9); c=V(x,.018,z); q0=c+dirv(a0)*R_*.10
    for r0,r1,y0,y1,s0,a_0,a_1 in((0,.55,0,.004,LEAFM,.72,.95),(.55,.93,.004,.012,LEAFM,.95,1.12),(.93,1.,.012,.040,LEAFL,1.12,1.05)):
      P=[];C=[]
      for t,w in zip(T,wv):
        for q,y,a_ in((r0,y0,a_0),(r1,y1,a_1)): P.append(q0*(1-q)+(c+dirv(t)*R_*w)*q+V(0,y,0)); C.append([a_,.05,.5,0])
      b.add(P,(0,1,0),np.tile(sw(s0),(len(P),1)),C,[t for k in range(m) for t in([2*k,2*k+2,2*k+1],[2*k+1,2*k+2,2*k+3])])
    for k in range(9): t=T[int((k+.5)/9*m)]; d=dirv(t); s_=V(-d[2],0,d[0])*.007; e=c+d*R_*.86+V(0,.016,0); o=q0+V(0,.012,0); b.add([o-s_,o+s_,e+s_*.3,e-s_*.3],(0,1,0),np.tile(sw(LEAFL),(4,1)),[1.15,0,.5,0],[[0,2,1],[0,3,2]])
  return b
# ---------------------------------------------------------------- 道具
def bed4():
  """甲溯要钻的花台：四个砖墩、铁角柱、一圈细铁框（台面在 bedT，人钻进去时台面让开）"""
  b=B(); X,Z_=2.75,2.25; y0=1.14
  for x in(-1,1):
    for z in(-1,1): boxc(b,(x*(X-.17),.55,z*(Z_-.17)),(.34,1.18,.34),BRK); boxc(b,(x*(X-.17),1.10,z*(Z_-.17)),(.42,.09,.42),STN); bar(b,(x*X,y0-.02,z*Z_),(x*X,y0+.46,z*Z_),.13,s=VERDD); blob(b,(x*X,y0+.52,z*Z_),(.08,.09,.08),BRASS,1,8,6)
  return b
def bedT():
  b=B(); X,Z_=2.75,2.25; y0=1.14
  for s_ in(-1,1): bar(b,(-X,y0+.42,s_*Z_),(X,y0+.42,s_*Z_),.05,s=VERDD); bar(b,(s_*X,y0+.42,-Z_),(s_*X,y0+.42,Z_),.05,s=VERDD); bar(b,(-X,y0+.02,s_*Z_),(X,y0+.02,s_*Z_),.05,s=VERDD); bar(b,(s_*X,y0+.02,-Z_),(s_*X,y0+.02,Z_),.05,s=VERDD)
  for s_ in(-1,1):
    for j in range(2): beam(b,(-X,y0+.10+j*.20,s_*(Z_-.03)),(X,y0+.10+j*.20,s_*(Z_-.03)),.07,.19,k=j+1,ao=.86+.14*j); beam(b,(s_*(X-.03),y0+.10+j*.20,-Z_),(s_*(X-.03),y0+.10+j*.20,Z_),.07,.19,k=j+2,ao=.86+.14*j)
  quad(b,[V(-X,y0,-Z_),V(X,y0,-Z_),V(X,y0,Z_),V(-X,y0,Z_)],V(0,-1,0),WOOD,ao=.45); quad(b,[V(-X,y0+.34,Z_),V(X,y0+.34,Z_),V(X,y0+.34,-Z_),V(-X,y0+.34,-Z_)],V(0,1,0),None,SOIL,.75)
  for x in np.linspace(-2.2,2.2,5): beam(b,(x,y0-.05,-Z_+.1),(x,y0-.05,Z_-.1),.10,.10,k=2,ao=.5)
  return b
def bedP():
  b=B(); r=rg(18)
  for k,(x,z) in enumerate([(-2.1,-1.5),(-1.0,-1.6),(.3,-1.5),(1.5,-1.6),(2.2,-1.2),(-2.2,-.2),(-1.1,-.1),(.1,0),(1.2,.1),(2.2,.3),(-2.0,1.4),(-.8,1.5),(.5,1.4),(1.7,1.5)]):
    m=[hibis(k+40,k%3,.78),monst(k+40,8,.7,.5),__import__('tree4').bush4(k+40,FB+BU),fern(k+40)][k%4]; merge(b,m,r.uniform(.8,1.05),(x+r.normal(0,.1),1.42,z+r.normal(0,.1)),r.random()*6)
  for k,(x,s_,L0,nq) in enumerate(((-2.35,1,.95,7),(-1.75,1,.40,3),(-.35,1,.62,5),(.95,1,.30,3),(1.35,1,1.05,8),(2.45,1,.50,4),(-2.2,-1,.55,4),(-.9,-1,1.0,8),(-.2,-1,.35,3),(1.6,-1,.70,5),(2.3,-1,.42,3))):
    for q in range(nq): strand(b,(x+(q-(nq-1)/2)*.085+r.normal(0,.03),1.63,s_*(2.31+r.uniform(0,.05))),(1,0,0),(L0+.12)*r.uniform(.6,1.1)*(1-.09*abs(q-(nq-1)/2)),int(r.integers(8)),r.random(),.04,2.3)
    for e in((-1,0,1) if nq>4 else (0,)): card(b,(x+e*.045*nq,1.62+.03*(e==0),s_*(2.26+.04*(e==0))),nz(V(e*.2,1.,s_*.8)),[1,0,e*.3],.20+.030*nq,.18+.022*nq,BU[0] if e else OA[0],nz(V(0,1,s_*.5)),[.98,.12,r.random(),1],.05)
  return b
def rack4():
  b=B()
  for s_ in(-1,1): bar(b,(-.65,.02,s_*.9),(-.65,1.25,s_*.9),.07,s=STEELD); bar(b,(.65,.02,s_*.9),(-.65,1.25,s_*.9),.06,s=STEELD); bar(b,(-.65,.05,s_*.9),(.72,.05,s_*.9),.07,s=STEELD)
  for x,y in((.55,.14),(.15,.52),(-.25,.90),(-.65,1.25)): bar(b,(x,y,-.95),(x,y,.95),.06,s=STEEL); [ring(b,V(x,y,z),.055,.014,sw_=BRASSD) for z in(-.9,.9)]
  for z in(-.5,.2,.6): rod(b,(-.5,1.05,z-.4),(-.52,1.05,z+.5),.035,COPPER,7)
  return b
def pipe4(): b=B(); rod(b,(0,-1.6,0),(0,1.6,0),.052,STEEL,10); [rod(b,(0,y-.05,0),(0,y+.05,0),.075,BRASS,10) for y in(-1.5,-.5,.5,1.5)]; return b
def brushh(b,y=0.,s=1.):
  beam(b,(-.19*s,y,0),(.19*s,y,0),.15*s,.075*s,k=1); r=rg(4)
  for i in range(9):
    for j in range(4): x,z=(-.16+i*.04)*s,(-.05+j*.034)*s; bar(b,(x,y-.03*s,z),(x+r.normal(0,.008),y-.15*s,z+r.normal(0,.012)),.024*s,s=YEL if (i+j)%3 else ORG,caps=False)
  rod(b,(0,y+.03*s,0),(0,y+.14*s,0),.045*s,BRASS,9)
def bhead(): b=B(); brushh(b,0,1.15); return b
def brush4(): b=B(); brushh(b,.16,1.5); rod(b,(0,.3,0),(0,2.15,0),.036,STEEL,9); [rod(b,(0,y,0),(0,y+.07,0),.052,BRASS,9) for y in(1.0,2.08)]; return b
def drain4():
  b=B(); disc(b,(0,.012,0),(0,1,0),.80,DARK,24,.5); ring(b,(0,.05,0),.78,.07,m=24,sw_=STEELD)
  for i in range(-3,4): x=i*.205; L=np.sqrt(max(.01,.74**2-x*x)); bar(b,(x,.055,-L),(x,.055,L),.065,.05,s=STEELD)
  for z in(-.36,.36): bar(b,(-.62,.045,z),(.62,.045,z),.05,.04,s=STEELD)
  for k in range(10): a=k*.628; blob(b,(np.cos(a)*.97,.0,np.sin(a)*.97),(.17,.07,.13),STONEM,.7,8,6)
  return b
def mark4():
  """地上接管子的位置：黄漆角线 + 一个铜接口"""
  b=B()
  for x in(-1,1):
    for z in(-1,1): quad(b,[V(x*.5-.16*(x>0)*2+.0 if x>0 else -.5,.03,z*.5+.03),V(x*.5 if x>0 else -.18,.03,z*.5+.03),V(x*.5 if x>0 else -.18,.03,z*.5-.03),V(x*.5-.32 if x>0 else -.5,.03,z*.5-.03)],V(0,1,0),None,YEL); quad(b,[V(x*.5-.03,.03,z*.34+.16),V(x*.5+.03,.03,z*.34+.16),V(x*.5+.03,.03,z*.34-.16),V(x*.5-.03,.03,z*.34-.16)],V(0,1,0),None,YEL)
  lathe(b,[(.22,0),(.22,.08),(.14,.10),(.14,.22),(.17,.24),(.10,.24),(.10,.1)],14,BRASS); return b
def gap4():
  b=B(); [bar(b,(0,-.02,z),(0,1.18,z),.12,s=YEL) for z in(-.58,.58)]; bar(b,(0,1.14,-.6),(0,1.14,.6),.12,s=YEL); 
  for k in range(4): z=-.42+k*.28; bar(b,(.065,1.14,z-.07),(.065,1.14,z+.03),.012,.13,s=DARK)
  return b
def wheel4(r_=.55):
  b=B(); a=np.linspace(0,2*np.pi,57); P=np.stack([np.cos(a)*r_,np.sin(a)*r_,0*a],1); u,v=sw(BRASS); tube(b,P,np.full(57,.052),10,(u,v,u,v)); rod(b,(0,0,-.09),(0,0,.10),.11,BRASSD,12); rod(b,(0,0,.10),(0,0,.13),.06,BRASS,10)
  for k in range(6): q=k*np.pi/3+np.pi/2; e=V(np.cos(q)*r_,np.sin(q)*r_,0); rod(b,e*.15,e,.030 if k else .036,RED if k==0 else BRASS,7,caps=False)
  blob(b,(0,r_+.0,.06),(.09,.09,.11),RED,1,10,8); return b
def vstU():
  """上层水阀座：从栈桥底下上来的粗水管 + 法兰 + 弯头"""
  b=B(); pipe(b,smooth([[-.35,-1.2,0],[-.35,.35,0],[-.33,.80,0],[-.12,1.08,0],[.10,1.10,0]]),.15,VERD,12); [rod(b,(-.35,y-.05,0),(-.35,y+.05,0),.24,VERDD,12) for y in(.06,.5)]; rod(b,(.02,1.10,0),(.10,1.10,0),.22,VERDD,12); rivets(b,[(-.35+np.cos(a)*.19,.115,np.sin(a)*.19) for a in np.arange(6)*1.047],(0,1,0)); return b
def vstD():
  b=B(); boxc(b,(0,.14,0),(.66,.32,.56),STN); pipe(b,smooth([[0,.28,-.02],[0,.70,-.02],[0,.93,.02],[0,.95,.10]]),.17,VERD,12); rod(b,(0,.30,-.02),(0,.38,-.02),.27,VERDD,12); rod(b,(0,.95,.04),(0,.95,.12),.24,VERDD,12); pipe(b,smooth([[0,.55,-.02],[-.45,.55,-.05],[-.62,.4,-.05],[-.62,-.1,-.05]]),.085,COPPER,8); pipe(b,smooth([[0,.55,-.02],[.45,.55,-.05],[.62,.4,-.05],[.62,-.1,-.05]]),.085,COPPER,8); return b
def dial4():
  b=B(); lathe(b,[(.86,-.05),(.86,.10),(.74,.14),(.66,.22),(.64,.56),(.76,.62),(.78,.70)],24,VERD); lathe(b,[(.78,.70),(.72,.73),(.70,.70),(0,.70)],24,BRASS); disc(b,(0,.705,0),(0,1,0),.68,CREAM,24)
  for k in range(24): a=k*np.pi/12; p=dirv(a); L=.10 if k%2 else .05; bar(b,p*.64+V(0,.712,0),p*(.64-L)+V(0,.712,0),.02,.006,s=DARK)
  rod(b,(0,.70,0),(0,.80,0),.09,BRASSD,12); rivets(b,[(np.cos(a)*.70,.34,np.sin(a)*.70) for a in np.arange(8)*.785],(0,1,0)); return b
def need4(): b=B(); b.add([[-.06,.03,.16],[.06,.03,.16],[.05,.03,-.40],[0,.03,-.62],[-.05,.03,-.40]],(0,1,0),np.tile(sw(RED),(5,1)),[1,0,.5,0],[[0,1,2],[0,2,4],[4,2,3]]); bar(b,(0,.0,.16),(0,.0,-.5),.08,.05,s=RED); rod(b,(0,-.03,0),(0,.07,0),.075,BRASS,12); return b
def sock4(): b=B(); rod(b,(0,-.24,0),(0,.02,0),.24,VERDD,14); ring(b,(0,.03,0),.2,.05,m=14,sw_=BRASS); return b
def gauge4():
  """三个水池的水位尺：木背板、铁框、刻度；原点在板中心，面朝 +x"""
  b=B(); boxc(b,(0,0,0),(.07,1.96,2.66),WOOD,m=1.4); 
  for z in(-1.33,1.33): bar(b,(.0,-1.05,z),(.0,1.05,z),.12,s=VERDD)
  for y in(-.98,.98): bar(b,(.0,y,-1.36),(.0,y,1.36),.12,s=VERDD)
  quad(b,[V(.04,-.90,1.24),V(.04,-.90,-1.24),V(.04,.90,-1.24),V(.04,.90,1.24)],V(1,0,0),None,WHITE,.92)
  for i in range(3):
    z=.8-i*.8
    for k in range(9): y=-.75+k*.19; bar(b,(.05,y,z+.38),(.05,y,z+.38-(.10 if k%2==0 else .06)),.006,.018,s=DARK,caps=False)
    disc(b,(.052,.84,z),(1,0,0),.055,[WATER_,LEAFM,13][i] if i<2 else 13,12)
  bar(b,(0,1.04,-1.4),(0,1.04,1.4),.2,.1); [bar(b,(-.02,-1.0,z),(-.02,-1.9,z),.09,s=VERDD) for z in(-1.1,1.1)]; return b
def table4(W=2.,D=1.,n=2):
  b=B(); r=rg(6)
  for k in range(int(round(D/.24))): z=-D/2+(k+.5)*.25*D/(int(round(D/.24))*.25); beam(b,(-W/2-r.uniform(0,.04),.775,z),(W/2+r.uniform(0,.04),.775,z),D/int(round(D/.24))-.012,.055,k=k,ao=r.uniform(.85,1.05))
  for x in(-1,1):
    for z in(-1,1): bar(b,(x*(W/2-.13),-.10,z*(D/2-.13)),(x*(W/2-.13),.75,z*(D/2-.13)),.105,.105,s=4,cell=WOOD,up=(0,0,1),ao=.94); boxc(b,(x*(W/2-.13),-.005,z*(D/2-.13)),(.21,.09,.21),STN,ry=.12*x*z,m=.5)   # 每条腿底下垫一块石头，稳稳坐在泥地上
    bar(b,(x*(W/2-.13),.24,-D/2+.1),(x*(W/2-.13),.24,D/2-.1),.05,.07,s=4,cell=WOOD)
  for z in(-1,1):
    zz=z*(D/2-.055); beam(b,(-W/2+.08,.685,zz),(W/2-.08,.685,zz),.05,.13,k=1 if z>0 else 2,ao=.80)
    m=2 if W<2.5 else 3
    for q in range(m): c=-W/2+W*(q+.5)/m; w_=W/m*.62; bar(b,(c-w_/2,.685,zz+z*.030),(c+w_/2,.685,zz+z*.030),.016,.100,s=2,cell=WOOD,ao=1.12); [bar(b,(c-w_/2,.685+e*.050,zz+z*.036),(c+w_/2,.685+e*.050,zz+z*.036),.018,.012,s=BRASSD) for e in(-1,1)]; [bar(b,(c+e*w_/2,.632,zz+z*.036),(c+e*w_/2,.738,zz+z*.036),.012,.018,s=BRASSD,up=(0,0,1)) for e in(-1,1)]; blob(b,(c,.685,zz+z*.056),(.026,.026,.022),BRASS,1,10,7)
  bar(b,(-W/2+.13,.24,0),(W/2-.13,.24,0),.07,.05,s=4,cell=WOOD); return b
def tab1():  # 实验一：两个玻璃水罐的铜底座 + 连着的软管 + 量杯
  b=table4(2.,1.); 
  for x,r_,h in((-.6,.12,1.72),(.35,.44,1.41)): lathe(b,[(r_+.062,.800),(r_+.066,.812),(r_+.062,.830),(r_+.040,.846),(r_+.008,.852)],40,BRASS,o=(x,0,0)); lathe(b,[(r_-.004,h-.022),(r_+.022,h-.020),(r_+.032,h-.008),(r_+.032,h+.008),(r_+.022,h+.020),(r_-.004,h+.022)],40,BRASS,o=(x,0,0))
  for p,q in((V(-.6,.880,.10),V(-.6,.880,.235)),(V(.12,.880,.33),V(.035,.880,.495))): d_=nz(q-p); rod(b,p,q,.030,BRASS,14); rod(b,p+d_*.004,p+d_*.030,.062,BRASSD,16); rod(b,q-d_*.050,q-d_*.030,.046,BRASSD,14); rod(b,q-d_*.018,q+d_*.004,.046,BRASSD,14) 
  pipe(b,smooth([[-.6,.880,.215],[-.59,.862,.30],[-.50,.832,.42],[-.30,.826,.49],[-.10,.840,.53],[.0,.866,.515],[.042,.880,.480]],8),.030,ORG,10)   # 软管两头插在两只水罐底下的铜嘴上，水真的连得通
  terra(b,.10,.14,(.88,.80,.30)); return b
def tab2():
  b=table4(3.,.9); [disc(b,(-1.05+k*.7,.808,0),(0,1,0),.23,[CLOTHL,SOIL,STEELD,TEALL][k],14) for k in range(4)]
  bar(b,(1.42,.80,-.3),(1.42,1.12,-.3),.03,s=2); return b
def cup4(k):
  """四个种子要喝什么：陶杯外面 + 里面不同的土"""
  b=B(); lathe(b,[(.13,-.18),(.14,-.17),(.175,.13),(.195,.14),(.195,.18),(.165,.18),(.16,.12)],16,[TERRAL,TERRA,BRICK,TEALL][k]); disc(b,(0,.125,0),(0,1,0),.165,[CLOTHL,SOIL,DARK,WATER_][k],16,.95); r=rg(k)
  if k<3: [blob(b,(r.uniform(-.09,.09),.13,r.uniform(-.09,.09)),(.025,.018,.022),[STONEL,2,STEELD][k],1,6,5) for _ in range(9)]
  return b
def drawer4():
  """种子抽屉柜：3 行 ×6 列，铜把手、小标签，顶上摆罐子；原点在柜子正中的地面，面朝 +z，宽 9.2"""
  b=B(); r=rg(12); W=9.2; H=2.02; boxc(b,(0,H/2,-.12),(W,H,.30),WOOD,m=1.3,ao=.7)
  for k in range(3):
    for i in range(6):
      x=-3.75+i*1.5; y=.50+k*.60; bar(b,(x-.68,y,.10),(x+.68,y,.10),.10,.50,s=VERD if (i+k)%2 else TEALL,ao=r.uniform(.88,1.06)); 
      for s_ in(-1,1): bar(b,(x-.60,y+s_*.17,.165),(x+.60,y+s_*.17,.165),.03,.04,s=CREAM,ao=.95)
      quad(b,[V(x-.20,y+.0,.156),V(x+.20,y+.0,.156),V(x+.20,y+.13,.156),V(x-.20,y+.13,.156)],V(0,0,1),None,WHITE,.95); c=[ORG,LEAFM,PINK,YEL,2,WATER_][(i*2+k)%6]; blob(b,(x,y+.065,.165),(.045,.045,.012),c,1,8,6); ring_=np.linspace(np.pi,2*np.pi,7); u,v=sw(BRASS); tube(b,np.stack([x+np.cos(ring_)*.10,y-.06+np.sin(ring_)*.08,np.full(7,.20)],1),np.full(7,.018),5,(u,v,u,v))
  bar(b,(-W/2-.08,H+.04,-.08),(W/2+.08,H+.04,-.08),.50,.09,s=2,cell=WOOD); bar(b,(-W/2-.04,.10,-.06),(W/2+.04,.10,-.06),.44,.22,s=2,cell=WOOD,ao=.7)
  for i in range(7): bar(b,(-4.5+i*1.5,.2,.13),(-4.5+i*1.5,H,.13),.09,.06,up=(0,0,1),s=4,cell=WOOD)
  T=['jar','pot','books','globe','vase','stack','can','bookflat','lamp','jar2','pot2','scale','books2','sack','bell']; x=-4.35   # 柜子顶上：十五样东西，不重样，间距有松有紧
  for k,t in enumerate(T):
    o=(x,H+.08,-.1+r.uniform(-.03,.03)); x+=r.uniform(.50,.72)
    if t in('jar','jar2'): c,h=(TEALL,1.) if t=='jar' else (CLOTHL,1.35); lathe(b,[(.12,0),(.14,.02),(.14,.24*h),(.10,.28*h),(.10,.31*h)],14,c,o=o); lathe(b,[(.12,.31*h),(.12,.35*h),(0,.36*h)],14,2,o=o)
    elif t in('pot','pot2'): terra(b,.13 if t=='pot' else .16,.2,o); [blade(b,V(*o)+V(0,.18,0),dirv(a),r.uniform(.2,.40),.05,.5 if t=='pot' else .9,2,sw(LEAFM),.7,1.,.5,wind=.1) for a in np.arange(7)*.9]; [hibi(b,V(*o)+V(np.cos(a)*.10,.36,np.sin(a)*.10),nz(V(np.cos(a),.8,1)),.13,2,.5) for a in(.5,2.4)] if t=='pot2' else None
    elif t in('books','books2'): L_=[RED,WATER_,YEL,VERDD] if t=='books' else [TERRA,CREAM,TEALD]; [boxc(b,(o[0]+j*.075-.1,H+.08+(.15-.018*((j*2)%3)),-.1),(.062,.30-.036*((j*2)%3),.22),(*sw(L_[j]),*sw(L_[j])),m=2.) for j in range(len(L_))]
    elif t=='bookflat': [boxc(b,(o[0]+.01*j,H+.11+j*.055,-.1),(.30-.03*j,.05,.21),(*sw(c),*sw(c)),m=2.,ry=.15*j) for j,c in enumerate((TEALD,BRICK,CLOTH))]; blob(b,(o[0],H+.29,-.1),(.05,.05,.05),RED,1,10,7)
    elif t=='vase': lathe(b,[(.09,0),(.13,.08),(.13,.18),(.06,.26),(.07,.30)],14,PLIGHT,o=o); [pipe(b,smooth([V(*o)+V(0,.28,0),V(*o)+V(dx*.5,.42,0),V(*o)+V(dx,.52,.02)],3),.007,LEAFM,4) for dx in(-.10,.02,.12)]; [hibi(b,V(*o)+V(dx,.54,.03),nz(V(dx,.4,1)),.14,q,.5) for dx,q in((-.10,0),(.02,2),(.12,1))]
    elif t=='globe': rod(b,o,V(*o)+V(0,.05,0),.09,2,12); blob(b,V(*o)+V(0,.20,0),(.125,.125,.125),WATER_,1,16,10); [blob(b,V(*o)+V(dx,.20+dy,.10),(.05,.035,.03),LEAFL,1,8,6) for dx,dy in((-.03,.04),(.05,-.02))]; a=np.linspace(-1.5,1.7,9); u,v=sw(BRASS); tube(b,[V(*o)+V(np.sin(q)*.15,.20+np.cos(q)*.15,0) for q in a],np.full(9,.010),5,(u,v,u,v))
    elif t=='stack': [terra(b,.14-.004*q,.17,(o[0],o[1]+q*.055,o[2]),[TERRA,TERRAL][q%2]) for q in range(4)]
    elif t=='can': merge(b,can4(),.62,o,.5)
    elif t=='lamp': lantern(b,V(*o)+V(0,.16,0),.85)
    elif t=='scale': rod(b,o,V(*o)+V(0,.03,0),.10,BRASSD,12); rod(b,o,V(*o)+V(0,.34,0),.014,BRASS,6); bar(b,V(*o)+V(-.19,.33,0),V(*o)+V(.19,.31,0),.018,s=BRASS); [(rod(b,V(*o)+V(dx,.32,0),V(*o)+V(dx,.17,0),.004,BRASSD,3,caps=False),lathe(b,[(0,.14),(.07,.15),(.085,.175)],12,BRASS,o=(o[0]+dx,o[1],o[2]))) for dx in(-.18,.18)]; blob(b,V(*o)+V(-.18,.185,0),(.04,.03,.04),ORG,1,8,5)
    elif t=='sack': blob(b,V(*o)+V(0,.12,0),(.14,.13,.12),CLOTH,.7,14,9); lathe(b,[(.05,.22),(.035,.25),(.08,.31)],10,CLOTHL,o=o)
    elif t=='bell': lathe(b,[(.12,0),(.10,.05),(.075,.15),(.03,.19),(0,.20)],14,BRASS,o=o); ring(b,V(*o)+V(0,.21,0),.025,.008,m=8,sw_=BRASSD)
  return b
def tray4(alive=0):
  b=B(); r=rg(3+alive); 
  for x in(-1,1): boxc(b,(x*.60,.33,0),(.14,.70,.74),WOOD,m=.9,ao=.85)
  beam(b,(-.72,.68,0),(.72,.68,0),.82,.06,k=1); beam(b,(-.6,.22,0),(.6,.22,0),.5,.05,k=2,ao=.6)
  for z in(-.30,.30): bar(b,(-.62,.76,z),(.62,.76,z),.045,.12,s=CREAM)
  for k in range(6): bar(b,(-.61+k*.244 if k in(0,5) else -.55+k*.22,.76,-.30),(-.61+k*.244 if k in(0,5) else -.55+k*.22,.76,.30),.035,.10,s=CREAM)
  quad(b,[V(-.6,.735,.3),V(.6,.735,.3),V(.6,.735,-.3),V(-.6,.735,-.3)],V(0,1,0),None,SOIL,.8)
  for j in range(5):
    if alive and j==2: continue
    x=-.44+j*.22; blob(b,(x,.77,r.uniform(-.05,.05)),(.072,.05,.095),[CLOTHL,ORG,CLOTHL][j%3],1,10,7); bar(b,(x-.02,.79,.02),(x+.03,.79,-.03),.012,.012,s=DARK)
  return b
def seed4(): b=B(); blob(b,(0,0,0),(.062,.05,.088),CLOTHL,1,12,8); blob(b,(0,.012,.0),(.05,.048,.06),ORG,1,10,7); pipe(b,smooth([[0,.03,-.08],[0,.07,-.11],[.02,.09,-.10]],4),.008,LEAFL,5); return b
def nurs4():
  """圆苗床：砖圈、石压顶、一圈小铁拱、中间留给幼苗"""
  b=B(); m=28; r=rg(44)
  for k in range(m):
    a,c=k*2*np.pi/m,(k+1)*2*np.pi/m; f=lambda t,q,y:V(np.cos(t)*q,y,np.sin(t)*q); u0,u1=BRK[0]+(BRK[2]-BRK[0])*(k%2)*.4,0; u1=u0+(BRK[2]-BRK[0])*.38; P=[f(c,1.62,-.05),f(a,1.62,-.05),f(a,1.56,.40),f(c,1.56,.40)]; n_=nz(f((a+c)/2,1,0)); b.add(P,n_,[(u0,BRK[3]),(u1,BRK[3]),(u1,BRK[3]-(BRK[3]-BRK[1])*.45),(u0,BRK[3]-(BRK[3]-BRK[1])*.45)],[[.75,0,.5,0]]*2+[[1,0,.5,0]]*2,[[0,1,2],[0,2,3]])
    k_=r.uniform(.86,1.06); g_=.006; quad(b,[f(c-g_,1.68,.47),f(a+g_,1.68,.47),f(a+g_,1.34,.47),f(c-g_,1.34,.47)],V(0,1,0),STN,ao=k_); quad(b,[f(c-g_,1.70,.38),f(a+g_,1.70,.38),f(a+g_,1.68,.47),f(c-g_,1.68,.47)],n_,STN,ao=.86); quad(b,[f(a+g_,1.34,.40),f(c-g_,1.34,.40),f(c-g_,1.34,.47),f(a+g_,1.34,.47)],-n_,None,STONEM,.6)
  disc(b,(0,.43,0),(0,1,0),1.36,SOIL,28,.85)
  for k in range(22): a=r.random()*6.28; q=r.uniform(.5,1.25); blob(b,(np.cos(a)*q,.43,np.sin(a)*q),(.05,.025,.045),[2,18,51][k%3],1,6,5)
  return b
CGF=lambda a,t:V(np.cos(a)*(1.50+.42*np.sin(t*1.75)-1.40*t**2.4),.45+4.35*t**.92,np.sin(a)*(1.50+.42*np.sin(t*1.75)-1.40*t**2.4))
def cage4():
  """苗床上的大花笼（整个花圃的地标）：六根铜肋立在铸铁座上，两道完整的箍，每个接头一只铜套，顶上一个大铜太阳"""
  b=B(); f=CGF; T_=np.linspace(0,1,15)
  for k in range(6):
    a=k*np.pi/3+.52; Q=[f(a,t) for t in T_]; up=V(-np.sin(a),0,np.cos(a)); pipe(b,Q,.062,BRASS,8); o=(np.cos(a)*1.5,0,np.sin(a)*1.5)
    lathe(b,[(.185,.46),(.185,.50),(.15,.52),(.10,.56),(.082,.62),(.078,.80),(.10,.82),(.10,.87),(.064,.89)],14,VERDD,o=o)      # 铸铁柱座
    for j in range(4): u=j*np.pi/2+a; rod(b,V(*o)+V(np.cos(u)*.165,.515,np.sin(u)*.165),V(*o)+V(np.cos(u)*.165,.56,np.sin(u)*.165),.022,BRASSD,6)
    for t in(.36,.70):                                                     # 肋和箍的接头：一只铜套、一颗大铆钉
      p,q=f(a,t-.018),f(a,t+.018); rod(b,p,q,.098,BRASSD,10); n_=nz(V(np.cos(a),0,np.sin(a))); blob(b,f(a,t)+n_*.10,(.05,.05,.05),YEL,1,8,6)
    for s_ in(-1,1): pipe(b,[f(a,.10+.24*j/9)+up*s_*(.30*np.sin(j/9*np.pi)) for j in range(10)],.024,BRASSD,6)                          # 花瓣形的铁花，两头都接在肋上
    m=f(a,.22); blob(b,m,(.10,.10,.10),BRASSD,1,10,8)
  for t,m,w in((.36,42,.046),(.70,30,.040)): y=f(0,t)[1]; rr=np.linalg.norm(f(0,t)[[0,2]]); [ring(b,V(0,y+d,0),rr,w*k,m=m,sw_=c) for d,k,c in((0,1,BRASS),(-.10,.55,VERDD))]
  lathe(b,[(0,4.60),(.12,4.60),(.30,4.62),(.50,4.72),(.58,4.82),(.50,4.96),(.20,5.06),(.12,5.22),(.14,5.28)],18,BRASSD)
  for ax in(0,1):                                                          # 大太阳：前后左右都看得见（两片十字）
    g=B(); blob(g,(0,5.72,0),(.34,.34,.12),YEL,1,18,12)
    for k in range(12): u=k*np.pi/6; L=.74 if k%2 else .58; bar(g,V(np.cos(u)*.34,5.72+np.sin(u)*.34,0),V(np.cos(u)*L,5.72+np.sin(u)*L,0),.10,.06,s=BRASS if k%2 else ORG,up=(0,0,1))
    merge(b,g,1.,(0,0,0),ax*np.pi/2)
  return b
def cageP():
  """花笼上爬的藤：只贴着肋脚长到一人多高，别把铜笼子盖没了；开白花和玫红花"""
  b=B(); r=rg(46); f=CGF
  for k in range(6):
    a=k*np.pi/3+.52
    for j in range([12,7,10,6,11,8][k]): t=(j+.5)/12*[.62,.42,.55,.34,.60,.46][k]; p=f(a,t); n_=nz(V(np.cos(a),.35,np.sin(a))+r.normal(0,.3,3)); pk=j%3==1; card(b,p+n_*.05+r.normal(0,.05,3),n_,[r.normal(0,.6),1,.1],r.uniform(.26,.42),r.uniform(.26,.42),CELL(2,3) if pk else (FB if j%4==1 else BU)[0],nz(n_+V(0,.5,0)),[.95,.12,r.random(),.7 if pk else 1],.05)
  return b
def nursP():
  """苗床里的小苗：一圈嫩芽、几朵小花"""
  b=B(); r=rg(45)
  for k in range(16):
    a=k*.393+r.uniform(-.08,.08); q=r.uniform(.98,1.2); o=dirv(a)*q+V(0,.42,0)
    for j in range(5): blade(b,o,dirv(r.random()*6.28),r.uniform(.12,.26),.045,r.uniform(.3,.9),2,sw(LEAFL if j%2 else LEAFM),.7,1.05,r.random(),wind=.2)
    if k%4==1: hibi(b,o+V(0,.22,0),nz(dirv(a)*.4+V(0,1,0)),.20,k//4%4,r.random())
  return b
def bellk(): b=B(); lathe(b,[(.44,-.30),(.46,-.27),(.44,-.24)],20,BRASS); lathe(b,[(.03,.41),(.05,.44),(.075,.49),(.05,.545),(0,.555)],10,BRASS); return b
def pot4(): b=B(); lathe(b,[(.115,0),(.12,.01),(.16,.17),(.185,.175),(.185,.235),(.155,.235),(.15,.20)],16,TERRA); disc(b,(0,.205,0),(0,1,0),.152,SOIL,14,.9); lathe(b,[(.1565,.10),(.158,.115)],16,WHITE); return b
def fbase4():
  """喷嚏花的底座：花盆（宽 2.5 倍、压低）加一圈平铺在地上的长叶子（芭蕉叶贴图），比垂下来的花瓣尖还低，不会戳穿花瓣；大小按花的 size 缩放"""
  b=pot4(); b.p[:]=[np.asarray(p,float)*np.array([2.5,1.12,2.5]) for p in b.p]; r=rg(77); u0,v0,u1,v1=BAN; Q=(-1.,-.5,0.,.5,1.); N_=8
  for k in range(9):
    d=dirv(k*2*np.pi/9+.30+r.normal(0,.09)); sd=V(-d[2],0,d[0]); L=r.uniform(1.14,1.36); W=L*r.uniform(.27,.33); rv=r.uniform(.3,.7); P=[];U=[];C=[];Nn=[]
    for j in range(N_+1):
      t=j/N_; x=.14+(L-.14)*t; y=.022+.046*np.sin(np.pi*min(1,t*1.15))*(1-t*.6)+.005*np.sin(t*11+k)
      for q in Q: P.append(d*x+sd*q*W/2+sd*.05*np.sin(t*2.6+k)*t+V(0,y+.022*abs(q)*np.sin(np.pi*min(1,t*.85+.12)),0)); U.append([u0+(u1-u0)*(q+1)/2,v1+(v0-v1)*t]); C.append([(.40+.34*t)*(.84 if q==0 else 1.),0,rv,0]); Nn.append(nz(V(0,1,0)+d*.10-sd*q*.16))
    I=[]; [I.extend([[5*j+q,5*j+5+q,5*j+q+1],[5*j+q+1,5*j+5+q,5*j+6+q]]) for j in range(N_) for q in range(4)]; b.add(np.array(P),np.array(Nn),U,C,I)
  return b
def lamp4():
  """院子和小路上的灯杆：样子同公用的 lamp，灯顶换成暖棕色（从高处往下看不再是一顶黑帽子）"""
  b=B(); log(b,[0,-.4,0],[0,2.15,0],.075,.055,8); log(b,[-.06,1.98,0],[.62,2.12,0],.04,.035,6); log(b,[0,1.6,0],[.36,2.04,0],.03,.03,5); rope(b,[.52,2.1,0],[.52,1.93,0],0,.01); lantern(b,[.52,1.72,0],1.25)
  for i,(p,u) in enumerate(zip(b.p,b.u)):
    p=np.asarray(p,float); u=np.array(u,float); m=(np.abs(u-np.array(sw(9))).max(1)<1e-6)&(p[:,1]>1.72+.115*1.25)&(p[:,1]<1.72+.26*1.25); u[m]=sw(2); b.u[i]=u
  return b
def cloth4():
  """遮光帘：一块旧的条纹帆布，铜环挂在两根钢丝上，中间微微兜着，两头垂着波浪边，破了两个口子"""
  b=B(); r=rg(9); nx,nz_=32,14; X=np.linspace(-2.5,2.5,nx+1); Z=np.linspace(-2.45,2.45,nz_+1)
  f=lambda x,z:V(x,-.34*(1-(z/2.45)**2)+.030*np.cos(x*np.pi/.625*.5)*(.35+.65*abs(z)/2.45),z)
  hole=lambda i,j:False
  for i in range(nx):
    s_=CLOTHL if (i//4)%2 else TEALL
    for j in range(nz_):
      if hole(i,j): continue
      P=[f(X[i],Z[j+1]),f(X[i+1],Z[j+1]),f(X[i+1],Z[j]),f(X[i],Z[j])]; ao=[1.05 if q%2 else 1.3 for q in(i,i+1,i+1,i)]; n_=nz(np.cross(P[1]-P[0],P[3]-P[0])); C=np.zeros((4,4)); C[:,0]=ao; C[:,1]=.02; C[:,2]=.5
      b.add(P,n_,np.tile(sw(s_),(4,1)),C,[[0,1,2],[0,2,3]]); C=C.copy(); C[:,0]*=.92; b.add([p_-V(0,.016,0) for p_ in P],-n_,np.tile(sw(s_),(4,1)),C,[[0,2,1],[0,3,2]])
    for g in(-1,1):                                                        # 两头的波浪边
      p,q=f(X[i],g*2.45),f(X[i+1],g*2.45); d=[.30+.12*np.sin((k/2.)*np.pi) for k in(i%2,i%2+1)]; Q=[p-V(0,d[0],0),q-V(0,d[1],0),q,p]
      for g2 in(-1,1): quad(b,[q_+V(0,0,g2*.008) for q_ in(Q if g2>0 else [Q[1],Q[0],Q[3],Q[2]])],V(0,.1,g2),None,s_,.9 if g2==g else .68)
  for z in(-2.45,2.45):
    for x in np.linspace(-2.5,2.5,9): p=f(x,z); ring(b,p+V(0,.10,0),.07,.016,m=8,sw_=BRASS); rope(b,p+V(0,.14,0),V(x,.62,z),0,.010)
    rod(b,(-2.55,.62,z),(2.55,.62,z),.022,STEELD,6)
  return b
def wire4():
  """遮光帘的滑轨：两根绷紧的钢索，两头吊到穹顶的肋上"""
  b=B()
  for z in(-2.5,2.5): rod(b,(-7.6,.62,z),(3.6,.62,z),.030,STEELD,5); rope(b,(-7.6,.62,z),(-9.0,8.6,z*1.2),0,.025); rope(b,(3.6,.62,z),(4.6,7.6,z*1.2),0,.025); rope(b,(-2.0,.62,z),(-2.2,9.8,z*1.1),0,.022); [rod(b,(x-.05,.62,z),(x+.05,.62,z),.06,BRASS,8) for x in(-7.6,-2.0,3.6)]
  return b
def shade4():
  """拉绳的滑轮架：铸铁圆柱、弯臂、卷草托"""
  b=B(); lathe(b,[(.17,0),(.17,.06),(.12,.12),(.07,.22),(.055,.5),(.05,1.72),(.075,1.80),(.075,1.88),(.05,1.94),(.05,2.06),(.085,2.12),(.03,2.24),(0,2.26)],12,VERDD); pipe(b,smooth([[0,1.90,0],[.12,2.02,0],[.30,2.02,0],[.40,1.94,0]]),.032,VERDD,8); pipe(b,smooth([[.03,1.45,0],[.20,1.52,0],[.26,1.70,0],[.18,1.80,0],[.12,1.72,0]]),.018,VERD,6)
  a=np.linspace(0,2*np.pi,17); u,v=sw(BRASS); tube(b,np.stack([.40+np.cos(a)*.13,1.80+np.sin(a)*.13,0*a],1),np.full(17,.028),6,(u,v,u,v)); [rod(b,(.40,1.80,0),(.40+np.cos(q)*.12,1.80+np.sin(q)*.12,0),.012,BRASS,5) for q in np.arange(5)*1.257]; rod(b,(.40,1.80,-.05),(.40,1.80,.05),.045,BRASSD,9); rope(b,(.27,1.8,0),(.14,.98,0),0,.016); rope(b,(.53,1.8,0),(.53,3.4,0),0,.012); return b
def handle4(): b=B(); rope(b,(0,.42,0),(0,.05,0),0,.018); blob(b,(0,-.02,0),(.06,.13,.06),RED,1,10,8); ring(b,(0,.08,0),.05,.018,sw_=BRASS); return b
def latch4():
  b=B(); rod(b,(-.78,0,0),(.78,0,0),.075,BRASS,10); blob(b,(-.80,0,0),(.12,.12,.12),BRASS,1,10,8); blob(b,(.80,0,0),(.12,.12,.12),BRASS,1,10,8); [boxc(b,(x,0,-.02),(.12,.26,.2),IRON,m=2.) for x in(-.35,.35)]; bar(b,(0,-.02,.02),(0,-.34,.06),.10,.07,s=RED); return b
def leaf1(seed=0):
  """一堆枯叶：一片片尖头带中脉的叶子叠起来"""
  b=B(); r=rg(seed); C=[(BRASSD,CLOTH),(BRICK,TERRA),(CLOTH,CLOTHL),(BRASSD,ORG),(SOIL,BRASSD),(MOSS,LEAFM)]
  for k in range(34):
    a=k*2.4; q=.44*np.sqrt(r.random()); y=.04+.30*(1-q/.48)*r.random(); L=r.uniform(.24,.36); w=L*r.uniform(.22,.30); c=V(np.cos(a)*q,y,np.sin(a)*q); up=nz(V(r.normal(0,.45),1,r.normal(0,.45))); e=nz(np.cross(up,dirv(r.random()*6.28))); sd=np.cross(up,e); s0,s1=C[int(r.choice(6,p=[.26,.22,.20,.14,.12,.06]))]; cu=r.uniform(.15,.5)
    for g in(-1,1):
      P=[]; [P.extend([c+e*L*(t-.5),c+e*L*(t-.5)+sd*g*w*ww+up*cu*w*ww]) for t,ww in zip((0,.25,.55,.8,1.),(.03,.85,1.,.55,0.))]; I=[]
      for n_ in range(4): I+=[[2*n_,2*n_+2,2*n_+1],[2*n_+1,2*n_+2,2*n_+3]]; I+=[[2*n_,2*n_+1,2*n_+2],[2*n_+1,2*n_+3,2*n_+2]]
      k_=.82 if g<0 else 1.; b.add(np.array(P),nz(up-sd*g*cu*.6),np.tile(sw(s1),(10,1)),np.tile([[.70*k_,.02,.5,0],[r.uniform(.8,1.)*k_,.02,.5,0]],(5,1)),I)
  return b
def doorL(m=1):
  """正门的一扇（宽 1.5 高 2.75，轴在 x=0，往 +x 方向伸）：铁框、圆拱窗格、压花铁板；两根老藤沿着门框爬"""
  b=B(); W,H=1.49*m,2.74; Z1=(0,0,1); r=rg(3+m)
  for x in(.055*m,W-.055*m): bar(b,(x,0,0),(x,H,0),.11,.13,up=Z1)
  for y,h in((.06,.12),(.98,.10),(H-.06,.12)): bar(b,(0,y,0),(W,y,0),.10,h)
  boxc(b,(W/2,.52,0),(abs(W)-.2,.80,.05),IRON,m=2.)
  for s_ in(-1,1):                                                         # 铁板上的压花：一圈边和一朵花
    P=[(W/2+(abs(W)/2-.20)*u,.52+.30*v,s_*.035) for u,v in((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))]; [bar(b,p,q,.035,.02,up=Z1,s=VERD) for p,q in zip(P,P[1:])]; [disc(b,(W/2+np.cos(k*1.047)*.12,.52+np.sin(k*1.047)*.12,s_*.034),(0,0,s_),.062,VERD,10) for k in range(6)]; disc(b,(W/2,.52,s_*.040),(0,0,s_),.06,BRASS,12)
    [rod(b,(x,y,s_*.06),(x,y,s_*.09),.032,BRASSD,7) for x in(.055*m,W-.055*m) for y in(.06,.5,.98,1.5,2.0,2.68)]
  f=lambda t,R_:V(W/2-np.cos(t*np.pi)*(abs(W)/2-.11)*R_,1.95+np.sin(t*np.pi)*.68*R_,0)
  for R_ in(1.,.55): [bar(b,f(j/10,R_),f((j+1)/10,R_),.05,.07,up=Z1,caps=False) for j in range(10)]
  for k in range(1,6): bar(b,f(k/6,.55),f(k/6,1.),.03,.05,up=Z1,caps=False)
  for x in(W*.34,W*.66): bar(b,(x,1.0,0),(x,1.95,0),.045,.06,up=Z1)
  bar(b,(0,1.95,0),(W,1.95,0),.05,.06); bar(b,(0,1.46,0),(W,1.46,0),.035,.05)
  ring_=np.linspace(0,2*np.pi,15); u,v=sw(BRASS)
  for s_ in(-1,1): tube(b,np.stack([W*.88+np.cos(ring_)*.09,1.22+np.sin(ring_)*.09,np.full(15,s_*.11)],1),np.full(15,.017),6,(u,v,u,v))
  for s_ in(1,-1):
    for P in([[.10*m,0,0],[.02*m,.8,0],[.16*m,1.6,0],[.06*m,2.3,0],[W*.35,2.66,0],[W*.75,2.60,0]],[[W*.92,.02,0],[W*.98,.5,0],[W*.80,.95,0],[W*.55,1.02,0]]):
      Q=smooth([[x,y,s_*.10] for x,y,_ in P],6); u_,v_=sw(14); tube(b,Q,np.linspace(.030,.010,len(Q)),4,(u_,v_,u_,v_))
      for k in range(int(len(Q)*1.9)): p=Q[int(r.integers(len(Q)))]+V(r.normal(0,.08),r.normal(0,.07),s_*r.uniform(.01,.06)); z=r.choice([.22,.34,.46])*r.uniform(.9,1.15); card(b,p,nz(V(r.normal(0,.25),.35,s_)),[r.normal(0,.6),1,0],z,z,(FB if k%5==0 else BU)[0],nz(V(0,.6,s_)),[.92,.10,r.random(),1],.03)
  return b
def doorR(): return doorL(-1)
def gateV(L=3.,H=2.7,seed=0):
  """拦路的藤墙：面朝 +z，宽 L；几根粗藤 + 密密的叶子 + 花"""
  b=B(); r=rg(seed+70)
  for k in range(7): x=-L/2+L*(k+.5)/7; P=smooth([[x,-.05,r.normal(0,.05)],[x+r.uniform(-.4,.4),H*.35,r.normal(0,.08)],[x+r.uniform(-.5,.5),H*.7,r.normal(0,.08)],[x+r.uniform(-.4,.4),H,0]],5); tube(b,P,np.linspace(.06,.03,len(P)),6,BARK,ao=np.full(len(P),.6))
  for k in range(int(34*L/3)): s_=1 if k%2 else -1; x=r.uniform(-.40,.40)*L; y=r.uniform(.42,H-.1); card(b,(x,y,s_*r.uniform(.03,.09)),nz(V(r.normal(0,.3),.35,s_)),[r.normal(0,.3),1,0],r.uniform(.6,.95),r.uniform(.6,.95),(FB if k%5==0 else BU)[0],nz(V(x*.1,.6,s_)),[.65+.35*y/H,.15,r.random(),1],.08)
  return b
def gateS(): return gateV(3.,2.6,1)
def gateX(): return gateV(6.,2.4,2)
def stone4():
  """笔记石：立着的圆顶石板，正面刻着六个小人手拉手一圈和一个音符"""
  b=B(); m=20; O=[(-.46,0),(-.46,.62)]+[(-.46*np.cos(a),.62+.36*np.sin(a)) for a in np.linspace(0,np.pi,m)[1:]]+[(.46,0)]; O=np.array(O); c=V(0,.45)
  for s_ in(-1,1): P=np.vstack([[c],O]); b.add(np.stack([P[:,0],P[:,1],np.full(len(P),s_*.17)],1),(0,0,s_),np.stack([STN[0]+(STN[2]-STN[0])*(P[:,0]/1.0+.5),STN[3]-(STN[3]-STN[1])*np.clip(P[:,1],0,1)],1),np.tile([.92,0,.5,0],(len(P),1)),[[0,1+j,2+j] if s_<0 else [0,2+j,1+j] for j in range(len(O)-1)]+[[0,len(O),1] if s_<0 else [0,1,len(O)]])
  for p,q in zip(O,O[1:]): d=q-p; n_=nz(V(-d[1],d[0],0)); quad(b,[V(*p,-.17),V(*p,.17),V(*q,.17),V(*q,-.17)],n_,None,STONEL,.95)
  q=b; b=B()
  for k in range(6): a=k*np.pi/3+.52; o=V(np.cos(a)*.24,.52+np.sin(a)*.24,.176); disc(b,o+V(0,.045,0),(0,0,1),.034,VERDD,10); quad(b,[o+V(-.035,-.05,0),o+V(.035,-.05,0),o+V(.018,.02,0),o+V(-.018,.02,0)],V(0,0,1),None,VERDD)
  a=np.linspace(0,2*np.pi,25); u,v=sw(VERDD); tube(b,np.stack([np.cos(a)*.335,.52+np.sin(a)*.335,np.full(25,.172)],1),np.full(25,.010),4,(u,v,u,v)); disc(b,(-.035,.47,.178),(0,0,1),.045,BRASSD,10); bar(b,(.005,.47,.178),(.005,.62,.178),.018,.01,s=BRASSD); bar(b,(.0,.62,.178),(.08,.585,.178),.03,.01,s=BRASSD)
  merge(q,b); merge(q,b,1.,(0,0,0),np.pi); b=q                              # 两面都刻，从哪边走过来都看得到
  for k in range(9): r=k*.7; blob(b,(np.cos(r)*.5,.02,np.sin(r)*.24),(.13,.07,.10),[STONEM,51,STONEL][k%3],.8,8,6)
  return b
def bpost4():
  """红按钮的高柱子：铁柱 + 拱臂 + 警示牌；原点在柱脚，按钮在 (0,4.2,.25)"""
  b=B(); lathe(b,[(.3,0),(.3,.12),(.18,.25),(.11,.5),(.10,4.0),(.17,4.15)],12,VERD); rod(b,(0,4.2,-.12),(0,4.2,.10),.62,VERDD,24); rod(b,(0,4.2,.10),(0,4.2,.13),.58,YEL,24)
  for k in range(12): a=k*np.pi/6; bar(b,V(np.cos(a)*.53,4.2+np.sin(a)*.53,.135),V(np.cos(a+.26)*.53,4.2+np.sin(a+.26)*.53,.135),.09,.012,up=(0,0,1),s=DARK)
  for s_ in(-1,1): pipe(b,smooth([[s_*.10,3.0,0],[s_*.42,3.3,0],[s_*.45,3.7,0]]),.035,BRASS,7)
  return b
def btn4(): b=B(); lathe(b,[(.44,0),(.44,.10),(.40,.18),(.26,.24),(0,.26)],24,RED); P=b.p[-1]; N_=b.n[-1]; b.p[-1]=np.stack([P[:,0],-P[:,2],P[:,1]],1); b.n[-1]=np.stack([N_[:,0],-N_[:,2],N_[:,1]],1); disc(b,(-.12,.14,.245),(-.2,.3,1),.07,PLIGHT,10); return b
# ---------------------------------------------------------------- 机器人：一台长满青苔的老浇水机，脸朝 +z
def latz(b,prof,m,s,o,ao=1.):
  """车出来的圆件，轴朝 +z（轮胎、轮毂、喇叭）"""
  lathe(b,prof,m,s); p=b.p[-1]; q=b.n[-1]; b.p[-1]=np.stack([o[0]+p[:,0],o[1]-p[:,2],o[2]+p[:,1]],1); b.n[-1]=np.stack([q[:,0],-q[:,2],q[:,1]],1); c=np.array(b.c[-1],float); c[:,0]*=ao; b.c[-1]=c
def rrect(b,c,hw,hh,rad,r_,s,z):
  """圆角长方形的一圈压边"""
  P=[(c[0]+sx*(hw-rad)+np.cos(a)*rad,c[1]+sy*(hh-rad)+np.sin(a)*rad,z) for sx,sy,a0 in((1,1,0),(-1,1,np.pi/2),(-1,-1,np.pi),(1,-1,1.5*np.pi)) for a in np.linspace(a0,a0+np.pi/2,6)]; P.append(P[0]); u,v=sw(s); tube(b,np.array(P,float),np.full(len(P),r_),6,(u,v,u,v))
def bot4():
  b=B(); r=rg(50)
  blob(b,(0,1.92,0),(3.2,1.72,1.92),TEAL,e=.26,m=44,n=18,ao0=.5); blob(b,(-.55,2.02,1.80),(1.62,.98,.165),sw_=CREAM,e=.3,m=30,n=10,ao0=.8)                    # 圆角大肚子
  for y,h in((.62,.10),(3.22,.10)): blob(b,(0,y,0),(3.26,h,1.985),BRASS,.24,44,6)         # 上下两道铜箍
  for x in(-2.35,-.35,2.35): 
    for s_ in(1,): bar(b,(x,.7,s_*1.915),(x,3.15,s_*1.915),.12,.05,up=(0,0,1),s=TEALD)
  rivets(b,[(x,y,1.95) for x in np.arange(-2.9,2.95,.29) for y in(.62,3.22)],(0,0,1),.036); rivets(b,[(x,y,1.945) for x in(-2.35,-.35,2.35) for y in np.arange(.9,3.1,.36)],(0,0,1),.030)
  blob(b,(0,.18,0),(3.36,.24,2.12),TEALD,.22,40,6); 
  for x in(-2.5,-1.25,0,1.25,2.5):                                                        # 轮子（卡在木板里）
    # 前排轮子：鼓鼓的橡胶胎、一圈胎纹、铜轮毂、五颗螺丝
    latz(b,[(.20,-.20),(.36,-.21),(.415,-.17),(.43,-.06),(.43,.08),(.415,.17),(.375,.215),(.30,.225),(.285,.19),(.0,.19)],30,STEELD,(x,.395,2.0)); latz(b,[(.285,.20),(.27,.235),(.20,.245),(.165,.275),(.10,.285),(.0,.29)],22,BRASS,(x,.395,2.0)); latz(b,[(.085,.28),(.080,.315),(.045,.335),(0,.338)],14,RED,(x,.395,2.0))
    for k in range(5): a=k*1.2566+x; blob(b,(x+np.cos(a)*.215,.395+np.sin(a)*.215,2.245),(.022,.022,.016),BRASSD,1,8,5)
    for k in range(15): a=k*.4189; d=V(np.cos(a),np.sin(a),0); q9=V(-d[1],d[0],0); o9=V(x,.395,2.03)+d*.428; bar(b,o9-V(0,0,.15),o9+V(0,0,.15),.055,.022,s=DARK,up=d,caps=False)
    for z in(-1.75,): rod(b,(x,.30,z-.22),(x,.30,z+.42 if z>0 else z+.22),.42,STEELD,16); rod(b,(x,.30,z+.42 if z>0 else z-.22),(x,.30,(z+.47) if z>0 else z-.26),.26,BRASS,14); disc(b,(x,.30,z+.475),(0,0,1),.09,RED,10)
  # 舱口的黑洞和框
  rod(b,(1.5,.95,1.86),(1.5,.95,1.965),.60,DARK,24); a=np.linspace(0,2*np.pi,25); u,v=sw(BRASS); tube(b,np.stack([1.5+np.cos(a)*.66,.95+np.sin(a)*.66,np.full(25,1.96)],1),np.full(25,.07),7,(u,v,u,v))
  # 面板压边、四角螺丝、铭牌、百叶散热口、铆上去的补丁、一道焊缝：远看有层次，近看不空
  rrect(b,(-.55,2.02),1.50,.86,.30,.035,BRASSD,1.955)
  for sx in(-1,1):
    for sy in(-1,1): blob(b,(-.55+sx*1.28,2.02+sy*.64,1.965),(.045,.045,.03),BRASS,1,10,6)
  bar(b,(-1.66,1.42,1.985),(-.94,1.42,1.985),.03,.17,s=BRASS,up=(0,1,0)); leaf3(b,(-1.42,1.37,2.0),(.7,.6,0),.15,.09,LEAFM,LEAFL); leaf3(b,(-1.20,1.37,2.0),(-.7,.6,0),.15,.09,LEAFL,LEAFM); [blob(b,(x_,1.42,2.0),(.018,.018,.012),BRASSD,1,8,5) for x_ in(-1.61,-.99)]
  rrect(b,(2.52,2.02),.40,.36,.08,.030,TEALD,1.94); bar(b,(2.13,2.02,1.925),(2.91,2.02,1.925),.02,.68,s=DARK,up=(0,1,0))
  for k in range(6): y_=1.76+k*.105; quad(b,[V(2.15,y_-.035,1.985),V(2.89,y_-.035,1.985),V(2.89,y_+.045,1.93),V(2.15,y_+.045,1.93)],V(0,.55,.83),None,TEALL,1.); bar(b,(2.15,y_-.04,1.982),(2.89,y_-.04,1.982),.012,.012,s=TEALD,caps=False)
  for (x_,y_,w_,h_) in((.62,1.05,.42,.34),(-2.62,1.18,.36,.44)):
    bar(b,(x_-w_/2,y_,1.945),(x_+w_/2,y_,1.945),.03,h_,s=TEALL,up=(0,1,0)); rivets(b,[(x_+sx*(w_/2-.05),y_+sy*(h_/2-.05),1.962) for sx in(-1,1) for sy in(-1,1)],(0,0,1),.022)
  bar(b,(-3.0,1.02,1.90),(.85,1.02,1.93),.035,.045,s=TEALD); bar(b,(2.12,1.38,1.93),(3.0,1.38,1.90),.035,.045,s=TEALD)
  # 一排表和指示灯
  for x,y,q in((-1.35,2.42,.30),(-.70,1.95,.20),(.20,2.45,.24)):
    rod(b,(x,y,1.90),(x,y,2.02),q+.05,BRASSD,18); disc(b,(x,y,2.024),(0,0,1),q,WHITE,18); a=.6+x; bar(b,(x,y,2.034),(x+np.cos(a)*q*.75,y+np.sin(a)*q*.75,2.034),.03,.006,s=RED); [bar(b,(x+np.cos(t)*q*.78,y+np.sin(t)*q*.78,2.03),(x+np.cos(t)*q*.95,y+np.sin(t)*q*.95,2.03),.014,.005,s=DARK) for t in np.arange(9)*np.pi/8]
  for k in range(3): blob(b,(1.05+k*.32,2.62,1.95),(.10,.10,.07),[RED,YEL,LEAFL][k],1,10,8)
  # 左边：听人哼歌的大铜喇叭
  P=[(-3.02,1.6,1.45),(-3.02,1.6,1.9)]; rod(b,*P,.12,BRASSD,12); lathe(b,[(.12,0),(.14,.10),(.22,.25),(.40,.40),(.56,.48),(.595,.485),(.60,.505),(.575,.52),(.54,.50),(.36,.36),(.14,.14)],36,BRASS); m=b.p[-1]; q=b.n[-1]; b.p[-1]=np.stack([-3.02+m[:,0],1.6-m[:,2],1.86+m[:,1]],1); b.n[-1]=np.stack([q[:,0],-q[:,2],q[:,1]],1)
  # 右边：带圆窗的水罐
  rod(b,(4.1,.35,.7),(4.1,2.75,.7),.98,COPPER,40,ao=.9); lathe(b,[(.98,2.75),(.92,2.95),(.6,3.14),(.2,3.22),(.2,3.4),(0,3.42)],40,TERRAL,o=(4.1,0,.7)); [ring(b,V(4.1,y,.7),1.0,.055,m=40,sw_=BRASS) for y in(.5,2.6)]; lathe(b,[(1.05,-.02),(1.05,.36),(.98,.4)],40,TEALD,o=(4.1,0,.7))
  rod(b,(4.1,1.5,1.55),(4.1,1.5,1.78),.60,BRASS,36); rod(b,(4.1,1.5,1.70),(4.1,1.5,1.80),.47,WARM,36); glow_(b,3); [bar(b,(4.1+np.cos(t)*.47,1.5+np.sin(t)*.47,1.81),(4.1-np.cos(t)*.47,1.5-np.sin(t)*.47,1.81),.05,.03,up=(0,0,1),s=BRASSD) for t in(0,np.pi/2)]
  pipe(b,smooth([[2.9,2.6,.7],[3.2,3.0,.7],[3.6,3.25,.7],[4.1,3.3,.7]]),.13,COPPER,10); pipe(b,smooth([[3.0,.8,.9],[3.3,.8,1.1],[3.6,.8,1.0]]),.10,COPPER,9)
  # 脖子、脑袋、脸
  lathe(b,[(1.0,3.45),(1.0,3.6),(.8,3.66),(.8,3.74)],22,BRASSD,o=(0,0,.2)); blob(b,(0,4.35,.2),(1.42,.74,1.10),e=.45,m=36,n=16,sw_=TEAL,ao0=.55); blob(b,(0,4.36,.36),(1.26,.60,.985),e=.42,m=34,n=14,cell=IRON,ao0=.75); blob(b,(0,3.78,.2),(1.30,.10,1.0),BRASS,.4,32,6)
  for s_ in(-1,1): rod(b,(s_*.65,4.40,1.12),(s_*.65,4.40,1.36),.42,BRASS,36); disc(b,(s_*.65,4.40,1.364),(0,0,1),.34,DARK,32); rod(b,(s_*1.36,4.35,.2),(s_*1.58,4.35,.2),.34,BRASS,18); rod(b,(s_*1.58,4.35,.2),(s_*1.66,4.35,.2),.20,RED,14); disc(b,(s_*.98,4.02,1.30),(s_*.25,0,1),.13,PINK,12)
  # 头顶的小花园：草皮、花、一把喷壶头天线
  blob(b,(0,5.02,.2),(1.30,.20,1.02),MOSS,.7,30,8,ao0=.7); blob(b,(.1,5.12,.15),(.95,.24,.72),LEAFM,.9,24,8,ao0=.7)
  pipe(b,smooth([[.75,5.0,-.2],[.8,5.6,-.2],[.95,5.95,-.1],[1.15,6.05,.1]]),.05,COPPER,8); lathe(b,[(.05,0),(.07,.05),(.22,.22),(.24,.25),(0,.27)],14,BRASS); m=b.p[-1]; q=b.n[-1]; b.p[-1]=m+V(1.15,6.02,.12)
  return b
def botP():
  """长在机器人身上的草木（叶子材质）"""
  b=B(); r=rg(51); 
  for k,(x,z,m,s) in enumerate([(-.7,.1,__import__('tree4').bush4(61,FB+BU),.62),(.25,-.2,monst(62,8,.55,.5),.9),(-.15,.55,flower(63,1,.30,.16,7),1.3),(.55,.5,flower(64,0,.30,.17,7),1.3),(-.95,.6,fern(65),.55),(.0,-.55,hibis(66,0,.55),.9)]): merge(b,m,s,(x,5.12,z+.2),r.random()*6)
  for k in range(26): a=r.random()*2*np.pi; x,z=3.2*np.sign(np.cos(a))*abs(np.cos(a))**.35,1.9*np.sign(np.sin(a))*abs(np.sin(a))**.35; x*=.92; z*=.92; card(b,(x,3.62+r.uniform(-.05,.1),z),nz(V(x*.12,1,z*.2)),[r.normal(0,1),.1,r.normal(0,1)],r.uniform(.6,1.),r.uniform(.6,1.),(FB if k%4==0 else BU)[0],nz(V(x*.1,1,z*.2)),[.95,.08,r.random(),1],.08)
  for x,l,s_ in((-2.75,1.7,1),(-1.95,1.0,1),(2.65,1.3,1),(3.1,1.9,1),(-2.4,1.8,-1),(.4,1.5,-1),(2.2,2.0,-1)):
    for q in range(6): strand(b,(x+(q-2.5)*.15+r.normal(0,.03),3.24+r.uniform(-.05,.05),s_*(1.985+r.uniform(0,.05))),(1,0,0),(l-.32)*r.uniform(.45,1.12)*(1-.07*abs(q-2.5)),int(r.integers(8)),r.random(),.06,1.9)
    r9=rg(int(900+x*10+s_*7))
    for q in range(7): card(b,(x+(q-3)*.145+r9.normal(0,.03),3.30+r9.uniform(-.05,.07),s_*(2.02+r9.uniform(0,.05))),nz(V(r9.normal(0,.25),.55,s_)),[r9.normal(0,.5),1,0],r9.uniform(.34,.48),r9.uniform(.34,.48),(FB if q%5==2 else BU)[0],nz(V(0,.7,.7*s_)),[.92,.08,r9.random(),1],.06)
  for k in range(9): a=k*.7; card(b,(4.1+np.cos(a)*.8,3.05,.7+np.sin(a)*.8),nz(V(np.cos(a)*.5,1,np.sin(a)*.5)),[np.cos(a),.2,np.sin(a)],.6,.6,(FB if k%3==0 else BU)[0],nz(V(np.cos(a)*.4,1,np.sin(a)*.4)),[.9,.06,r.random(),1],.08)
  for k in range(16): x,y=r.choice([-1,1])*r.uniform(2.2,3.1),r.uniform(2.7,3.5); card(b,(x,y,1.99),nz(V(0,.4,1)),[r.normal(0,.4),1,0],r.uniform(.4,.7),r.uniform(.4,.7),(FB if k%5==0 else BU)[0],nz(V(0,.6,.8)),[.9,.08,r.random(),1],.05)
  import tree4 as T4
  for k,(x,z,m,s_) in enumerate(((-3.35,2.05,fern(81),.42),(-3.05,2.25,T4.bush4(82,BU),.30),(-1.86,2.16,flower(83,0,.22,.12,5),.9),(-.55,2.22,fern(84),.34),(.62,2.12,T4.bush4(85,FB),.26),(.98,2.26,flower(86,2,.20,.11,4),.8),(1.95,2.2,fern(87),.40),(3.2,2.1,monst(88,5,.40,.40),.55))): merge(b,m,s_,(x,.0,z),k*1.3)   # 履带缝里长出来的几丛：种类、大小都不一样
  return b
def arm4():
  """水枪手臂：一节节的铜软管，头上一个花洒；从原点往 +z 伸 2.6 米"""
  b=B(); blob(b,(0,0,0),(.36,.40,.40),BRASS,.8,18,10); pipe(b,[(0,0,.2),(0,0,1.9)],.19,TEAL,12); [ring(b,V(0,0,0),.0001,.0001) for _ in()]
  for k in range(7): z=.42+k*.22; rod(b,(0,0,z-.045),(0,0,z+.045),.245,TEALD if k%2 else COPPER,14)
  lathe(b,[(.20,0),(.22,.10),(.22,.18),(.42,.52),(.46,.56),(.46,.62),(0,.66)],36,RED); m=b.p[-1]; q=b.n[-1]; b.p[-1]=np.stack([m[:,0],-m[:,2],1.95+m[:,1]],1); b.n[-1]=np.stack([q[:,0],-q[:,2],q[:,1]],1); disc(b,(0,0,2.615),(0,0,1),.40,BRASS,36)
  for k in range(13): a=k*2.4; q=.09*np.sqrt(k)*1.05; disc(b,(np.cos(a)*q,np.sin(a)*q,2.622),(0,0,1),.030,DARK,14)
  return b
def lid4():
  """检修盖：轴在上边（原点），圆盖往下挂"""
  b=B(); rod(b,(0,-.50,.02),(0,-.50,.12),.70,BRASS,26); rod(b,(0,-.50,.12),(0,-.50,.15),.56,ORG,24); rivets(b,[(np.cos(a)*.63,-.50+np.sin(a)*.63,.12) for a in np.arange(10)*.628],(0,0,1),.04); [rod(b,(x,.02,-.02),(x,.02,.16),.07,BRASSD,9) for x in(-.3,.3)]; bar(b,(-.3,.02,.07),(.3,.02,.07),.09,s=BRASSD); pipe(b,smooth([[-.24,-.66,.15],[-.2,-.66,.26],[.2,-.66,.26],[.24,-.66,.15]]),.035,STEELD,7)
  for k in range(3): a=k*2.094+np.pi/2; bar(b,(0,-.42,.16),(np.cos(a)*.26,-.42+np.sin(a)*.26,.16),.07,.02,s=DARK) if k==0 else None
  return b
def spout4():
  """靠墙的浇花石槽：狮子口换成一片大叶子"""
  b=B(); boxc(b,(0,.55,0),(1.5,1.3,.3),STN,m=.75); boxc(b,(0,.16,.42),(1.7,.34,.62),STN,m=.85); quad(b,[V(-.7,.30,.65),V(.7,.30,.65),V(.7,.30,.2),V(-.7,.30,.2)],V(0,1,0),None,WATER_,.9); rod(b,(0,.92,.15),(0,.88,.42),.05,BRASS,9); boxc(b,(0,1.24,0),(1.7,.12,.42),STN,m=.85); return b
def barrow4():
  """园丁的手推车，装着花盆"""
  b=B(); beam(b,(-.32,.34,-.5),(-.32,.34,.45),.03,.30,k=1); beam(b,(.32,.34,-.5),(.32,.34,.45),.03,.30,k=2); beam(b,(0,.22,-.5),(0,.22,.45),.62,.04,k=0); beam(b,(-.32,.34,-.5),(.32,.34,-.5),.03,.30,k=3); beam(b,(-.32,.38,.47),(.32,.38,.47),.03,.36,k=3)
  for x in(-.30,.30): log(b,(x,.30,.4),(x*1.1,.52,-1.25),.03,.028,6); bar(b,(x,.2,-.42),(x,0,-.46),.05,s=STEELD)
  a=np.linspace(0,2*np.pi,17); u,v=sw(STEELD); tube(b,np.stack([0*a,.26+np.cos(a)*.24,.78+np.sin(a)*.24],1),np.full(17,.035),6,(u,v,u,v)); [bar(b,(0,.26,.78),(0,.26+np.cos(q)*.24,.78+np.sin(q)*.24),.03,s=2) for q in np.arange(6)*1.047]; rod(b,(-.1,.26,.78),(.1,.26,.78),.05,BRASSD,8); [bar(b,(x,.26,.78),(x*2.2,.28,.42),.035,s=STEELD) for x in(-.1,.1)]
  merge(b,potC(),.8,(-.12,.24,.12)); merge(b,potC(),.7,(.14,.24,-.22),2); return b
def can4():
  b=B(); lathe(b,[(.17,0),(.18,.02),(.17,.30),(.12,.34)],14,TEAL); disc(b,(0,.33,0),(0,1,0),.12,DARK,12); pipe(b,smooth([[.15,.08,0],[.32,.22,0],[.42,.40,0]]),.028,TEALD,7); lathe(b,[(.03,0),(.07,.06),(0,.07)],10,BRASS,o=(.42,.39,0)); a=np.linspace(-1.2,1.9,9); u,v=sw(BRASS); tube(b,np.stack([-.10-np.cos(a)*.16,.26+np.sin(a)*.16,0*a],1),np.full(9,.016),5,(u,v,u,v)); return b
def bench4():
  """北平台的工作台：花盆、水壶、铲子、一摞陶盆"""
  b=table4(2.4,.8); merge(b,potC(),.9,(-.85,.80,0)); merge(b,can4(),1.,(.75,.80,.1),.6)
  for k in range(4): terra(b,.16-.004*k,.20,(.1,.80+.07*k,-.12),[TERRA,TERRAL][k%2])
  bar(b,(-.35,.83,.18),(.05,.83,.26),.035,.03,s=2); b.add([[.05,.835,.20],[.05,.835,.32],[.26,.835,.31],[.30,.835,.27],[.26,.835,.23]],(0,1,0),np.tile(sw(STEEL),(5,1)),[1,0,.5,0],[[0,1,2],[0,2,3],[0,3,4]])
  beam(b,(-1.0,.30,-.2),(1.0,.30,-.2),.3,.05,k=2); [terra(b,.17,.2,(x,.33,-.2),TERRAL) for x in(-.6,-.15,.5)]
  return b
def sacks4():
  """三袋肥料和一只木桶"""
  b=B(); [blob(b,(x,y,z),(.36,.20,.26),s_,.6,16,10,ao0=.55) for x,y,z,s_ in((-.3,.19,.05,CLOTHL),(.32,.18,-.02,CLOTH),(.02,.52,.02,CLOTHL))]; lathe(b,[(.24,0),(.30,.28),(.30,.36),(.25,.62)],14,2,o=(.95,0,.05)); [ring(b,V(.95,y,.05),.295,.02,m=14,sw_=STEELD) for y in(.18,.46)]; disc(b,(.95,.56,.05),(0,1,0),.25,WATER_,14,.8); return b
def dvine(seed=61):
  """穹顶外面的爬藤：顺着肋贴着玻璃往上爬，越往上越细；直接用第四章局部坐标"""
  b=B(); r=rg(seed); u,v=sw(14); hole=lambda p:any(np.hypot(p[0]-x,p[2]-z)<R_*1.05 for x,z,R_ in HOLES)
  for k in range(24):
    if r.random()<.10: continue
    a0=k*np.pi/12+r.normal(0,.01); T1=r.uniform(.14,.36)*(1.2 if .6<a0<2.6 else 1.); w0=r.uniform(.6,1.15); n=int(T1*46); w_=r.uniform(-.03,.03)
    if abs(dp(a0,0)[0])<6 and dp(a0,0)[2]>20: continue
    P=[]
    for i in range(n+1):
      t=T1*i/n; p=dp(a0+w_*i/n+.012*np.sin(i*.9+k),t)+nz(nd(a0,t))*.24
      if hole(p): break
      P.append(p)
    if len(P)<4: continue
    tube(b,P,np.linspace(.085,.022,len(P)),4,(u,v,u,v))
    for i,p in enumerate(P):
      q=i/len(P); t=T1*i/n; n0=nz(nd(a0,t)); tg=nz(P[min(i+1,len(P)-1)]-P[max(i-1,0)]); sd=np.cross(tg,n0)
      for c in range(max(2,int(4.4*(1-.5*q)+r.random()))): s_=r.uniform(.40,.74)*(1-.30*q); o=p+sd*np.clip(r.normal(0,.42*w0*(1-.70*q)),-.42,.42)+n0*r.uniform(.02,.16); z=r.random(); nn=nz(n0+r.normal(0,.20,3)); card(b,o,nn,nz(tg+sd*r.uniform(-.9,.9)),s_,s_,IVY if z<.86 else FB[0],nz(n0+V(0,.35,0)),[r.uniform(.80,1.),.10,r.random(),1],.10)
      if i%2==0 and r.random()<.7: strand(b,p+V(0,.1,0)+n0*.25+sd*r.normal(0,.25),sd,r.uniform(.6,1.5),int(r.integers(8)),r.random(),.05,1.4)
  return b
def wvine(seed=63):
  """圆墙里外往上爬的藤：从地上一根根长起来，藤茎不断，叶子有大有小、下密上疏；直接用第四章局部坐标"""
  b=B(); r=rg(seed); u,v=sw(14)
  for k in range(92):
    a0=k*np.pi/46+r.normal(0,.018); out=k%2==0; p0=pol(a0,R0)
    if (abs(p0[0])<6.2 and p0[2]>20) or (p0[0]>8 and -22.8<p0[2]<-13.2) or r.random()<.16: continue
    g=1 if out else -1; H=r.uniform(4.2,7.2) if r.random()<(.85 if out else .6) else r.uniform(1.6,3.); n=max(5,int(H/.42)); amp=r.uniform(.004,.016); ph=r.random()*6; dr=r.uniform(-.03,.03); n0=nz(V(np.cos(a0),0,np.sin(a0)))*g; tg0=V(-np.sin(a0),0,np.cos(a0))
    f=lambda t,o=0.:pol(a0+dr*t+o+amp*np.sin(t*7+ph),R0+g*.27)+V(0,H*t-.1,0)
    P=[f(i/n) for i in range(n+1)]; tube(b,P,np.linspace(.045,.012,n+1),4,(u,v,u,v))
    for t0 in(.25,.5):                                                     # 岔出去的细茎
      if r.random()<.75: s_=r.choice([-1,1]); q=[f(t0+.07*i)+tg0*s_*(.16*i) for i in range(5)]; tube(b,q,np.linspace(.02,.008,5),3,(u,v,u,v)); [card(b,p+n0*.08,nz(n0+r.normal(0,.2,3)),[r.normal(0,.8),1,0],.42,.42,BU[0],nz(n0+V(0,.4,0)),[.9,.12,r.random(),1],.05) for p in q[1:]]
    for i,p in enumerate(P):
      t=i/n
      for c in range(max(2 if out else 1,int((6.4 if out else 4.2)*(1-.75*t)+r.random()))): s_=r.uniform(.30,.74)*(1-.35*t); o=p+tg0*np.clip(r.normal(0,(.62 if out else .42)*(1-.5*t)),-1.3,1.3)+n0*r.uniform(.03,.22)+V(0,r.uniform(-.2,.2),0); z=r.random(); card(b,o,nz(n0+r.normal(0,.28,3)),[r.normal(0,.8),1,r.normal(0,.3)],s_,s_*r.uniform(.8,1.),BU[0] if z<.42 else OA[0] if z<.62 else OA[1] if z<.80 else FB[0] if z<.92 else MON,nz(n0+V(0,.5,0)),[r.uniform(.58,.78)+.28*t,.12,r.random(),1],.07)
      if i>1 and r.random()<(.62 if out else .5): L=min(p[1]-.05,r.uniform(.6,1.5)); (strand(b,p+tg0*r.normal(0,.30)+n0*r.uniform(.12,.26),tg0*g,L,int(r.integers(8)),r.random(),.06,2.2,top=r.uniform(.62,.92)) if L>.25 else None)
  return b
def skirt(b,r,y,L,m,a0,drop,segs,W,dark=.34,lite=.96,jit=.10,flat=False):
  """松树的一层枝裙：m 根枝子绕一圈，从树干往外、往下斜 drop，梢上微微翘"""
  u0,v0,u1,v1=PN; vm=(v0+v1)/2; ss_=np.linspace(0,1,segs+1)
  for k in range(m):
    a=a0+k*6.283/m+r.normal(0,jit); d=dirv(a); l=L*r.uniform(1-1.4*jit,1+1.2*jit); sd=V(-d[2],0,d[0]); w=l*W; rnd=r.random(); P=[];U=[];C=[]; y1=y+r.uniform(-.10,.10)
    Q=(-1,1) if flat else (-1,0,1)
    for t in ss_:
      for q in Q: P.append(d*l*t+V(0,y1-drop*l*(t*1.16-.16*t*t*t)-abs(q)*w*.30*t,0)+sd*w*q*(.62+.38*min(1,t*2.2))); U.append((u0+(u1-u0)*t,[v0,vm,v1][q+1])); C.append([dark+(lite-dark)*t-(.07 if q else 0),.26*t,rnd,1])
    I=[[0,1,3],[0,3,2]] if flat else []; [I.extend([[g*3+q,g*3+q+1,g*3+q+4],[g*3+q,g*3+q+4,g*3+q+3]]) for g in range(0 if flat else segs) for q in(0,1)]; b.add(np.array(P),nz(d*.85+V(0,.62,0)),U,C,I)
def core(b,H,y0,r0,m,ao=.30):
  """枝裙里头的深色芯：不让人从树中间看穿过去"""
  u,v=sw(LEAFM); tube(b,[[0,y0,0],[0,y0+.35,0],[0,(y0+H)*.55,0],[0,H-.25,0]],[r0*.5,r0,r0*.50,.03],m,(u,v,u,v),ao=np.array([ao*.7,ao,ao*1.15,ao*1.6]))
def pine4(seed,far=False):
  """第四章的松树：一层压一层往下斜的枝裙，树干通到尖顶。远的那种层数少，轮廓一样"""
  r=rg(seed); b=B(); H=9.8; 
  if far:
    tube(b,[[0,-.4,0],[0,H*.55,0],[0,H-.3,0]],[.26,.17,.03],4,BARK,ao=[.5,.24,.3]); W=9
    for w in range(W): t=w/(W-1); skirt(b,r,2.45+(H-2.95)*t,2.55*(1-t)**.85+.46,6 if t<.7 else 4,w*.9,.78,1,.66,.34,.96,.06,True)
  else:
    tube(b,[[0,-.4,0],[0,1.2,0],[.03,H*.55,0],[0,H-.2,0]],[.33,.24,.13,.03],7,BARK,ao=[.6,.42,.25,.3],flare=.4); W=18
    for w in range(W): t=w/(W-1); skirt(b,r,2.25+(H-2.75)*t**.97,2.65*(1-t)**.84+.42,max(6,int(round(10*(1-t*.4)))),w*2.4,.74-.08*t,2 if t<.75 else 1,.36+.14*t,.36,1.0)
  for k in range(3): d=dirv(k*1.047); o=V(0,H-.85,0); u0,v0,u1,v1=PN; b.add([o-d*.30,o+d*.30,V(0,H+.45,0)],nz(np.array([-d*.8+[0,.5,0],d*.8+[0,.5,0],[0,1,0]])),[(u0+.05,v0+.03),(u0+.05,v1-.03),(u1,(v0+v1)/2)],[[.7,.2,.5,1]]*2+[[1,.35,.5,1]],[[0,1,2]])
  return b
def cutbox(b,X,Y,Z):
  """去掉一个方盒子里的面（出口石拱正中不要有粗藤横过去）"""
  m=b.out(); c=m['p'][m['i']].mean(1); k=(c[:,0]>X[0])&(c[:,0]<X[1])&(c[:,1]>Y[0])&(c[:,1]<Y[1])&(c[:,2]>Z[0])&(c[:,2]<Z[1]); m['i']=m['i'][~k]; return m
def pebb4():
  """半埋在土里的小石子：扁圆、有深有浅，不再是一堆掰开的馒头"""
  b=B(); r=rg(77)
  for k in range(6): a=k*2.4; q=.03+.20*np.sqrt(k/6); s=(.060,.018,.034,.014,.024,.012)[k]*r.uniform(.85,1.15); blob(b,(np.cos(a)*q,-s*.12,np.sin(a)*q),(s*1.2,s*.62,s*r.uniform(.8,1.1)),[STEEL,STONEM,STEELD,STEEL,STONEM,STEELD][k],.92,8,3,ao0=.22,ao1=.56,bot=-.12)
  return b
def pineh4():
  """最远山坡上的小松树：四层枝裙 + 深色的芯，轮廓是完整的锯齿锥"""
  b=B(); r=rg(9); H=10.; tube(b,[[0,-.3,0],[0,H-.4,0]],[.24,.05],3,BARK,ao=[.5,.4])
  for w in range(6): t=w/5; skirt(b,r,2.5+6.3*t,2.5*(1-t)**.85+.55,4 if t<.8 else 3,w*.8,.80,1,.92,.50,.92,.04,True)
  return b
def mush(seed):
  """红蘑菇：圆圆的伞、奶白的圆点、鼓鼓的柄（换掉公用那个有棱角的）"""
  r=rg(seed); b=B()
  for k,(x,z,s) in enumerate([(0,0,1.),(.13,.07,.64),(-.09,.11,.50)]):
    H=.15*s; o=(x,0,z); lathe(b,[(.034*s,-.03),(.030*s,.02),(.021*s,H*.7),(.024*s,H)],8,CREAM,o=o); lathe(b,[(.020*s,H-.006),(.070*s,H-.010),(.088*s,H-.002),(.090*s,H+.012*s),(.078*s,H+.036*s),(.050*s,H+.058*s),(.020*s,H+.068*s),(0,H+.070*s)],14,RED,o=o)
    for q in range(6 if k==0 else 4): a=q*2.4+r.random()*.6; t=.25+.62*(q/6); nrm=nz(V(np.cos(a)*t,1.05-t*.8,np.sin(a)*t)); c=V(x+np.cos(a)*.083*s*np.sin(t*1.45),H+.004+.066*s*np.cos(t*1.45),z+np.sin(a)*.083*s*np.sin(t*1.45)); disc(b,c+nrm*.003,nrm,(.0145-.003*(q%3))*s,WHITE,8)
  return b
def flower4(seed,cx,h,s,n,flat=.35):
  """小野花：茎从土里长出来，花头正好坐在茎顶上，跟着同一阵风动（换掉公用那个头和茎分家的）"""
  r=rg(seed); b=B(); u,v=sw(LEAFM)
  for k in range(n):
    a=r.random()*6.283; q=.17*np.sqrt(r.random()); o=V(np.cos(a)*q,-.07,np.sin(a)*q); H=h*r.uniform(.65,1.15)+.07; l=V(r.normal(0,.05),0,r.normal(0,.05)); z=r.random(); d=dirv(a); P=[o,o+V(0,H*.5,0)+l*.25,o+V(0,H,0)+l]; W_=(0.,.22,.7)
    tube(b,P,[.0085,.007,.006],3,(u,v,u,v),ao=V(.72,.85,1.),wind=V(*W_))
    nrm=nz(V(d[0]*flat+r.normal(0,.2),1,d[2]*flat+r.normal(0,.2))); ss_=s*r.uniform(.85,1.2); card(b,P[2]-nrm*ss_*.02,nrm,nz(V(r.random()-.5,.02,r.random()-.5)),ss_,ss_,CELL((cx%2)*.5,3+(cx//2)*.5,.5,.5,.003),nz(nrm*.5+[0,.8,0]),[1,.7,z,1],-ss_*.12)
    for g in(-1,1): blade(b,o,d*g,H*r.uniform(.40,.62),.030,.6,2,sw(3),.42,.85,z,wind=.25)
  return b
def grass4(seed,n,L,w,rad,segs=2):
  """草丛：叶片少几根、宽一点，远看不会断成一串点"""
  r=rg(seed); b=B()
  for k in range(n): a=r.random()*6.283; q=rad*np.sqrt(r.random()); blade(b,V(np.cos(a*1.7+k)*q,-.05,np.sin(a*1.7+k)*q),dirv(a),L*r.uniform(.6,1.15)+.03,w*r.uniform(.85,1.25),r.uniform(.25,.8),segs,(0,0),.24,.80,r.random(),tipw=.005)
  return b
def straw4(seed=71):
  """散在地上的干草"""
  b=B(); r=rg(seed)
  for k in range(110): q=abs(r.normal(0,.42)); a=r.random()*6.28; o=V(np.cos(a)*q,.004+.05*max(0,1-q*1.6)*r.random(),np.sin(a)*q); e=dirv(r.random()*6.28); L=r.uniform(.10,.26); sd=V(-e[2],0,e[0])*.007; h=V(0,r.uniform(0,.03),0); b.add([o-sd,o+sd,o+e*L+sd+h,o+e*L-sd+h],(0,1,0),np.tile(sw([YEL,CLOTHL,CLOTH,WARM][k%4]),(4,1)),[r.uniform(.7,1.),0,.5,0],[[0,1,2],[0,2,3],[2,1,0],[3,2,0]])
  return b
if __name__=='__main__':
  ML={}
  for n in('dome','hall','walls'): ML[n+'4'],ML['g'+n]=globals()[n]()
  ML.update(bridge4=bridge(),deck4=deck(),floor4=floor(),step4=step())
  ML.update(monst=monst(1),monst_b=monst(2,9,1.25,.95),banan=banan(3),banan_b=banan(4,1.9,8,1.9),palm=palm(5),palm_b=palm(6,4.2,15,2.3),tfern=tfern(7),tfern_b=tfern(8,1.1,13,1.5),hang=hang(1),hang_b=hang(2,9,2.4,.8),hang_c=hang(9,13,4.2,1.25),garl=garl(3),monF=monF(3),ivyw=ivyw(3),ivyw_b=ivyw(4,1.4,2.5,22),vcol=vcol(5),hibR=hibis(21,0),hibO=hibis(22,1),hibP=hibis(23,2),pebb=pebb4(),lily=lily_(1),lily_b=lily_(2),crot=crot(31),crot_b=crot(32,7),boug=boug(33),boug_b=boug(34,1.1,1.8,15),pitch=pitch(35),litter=litter(36),litter_b=litter(37),debris=debris(38),dvine=cutbox(dvine(),(12.6,18.6),(6.2,9.4),(-21.2,-15.0)),wvine=wvine(),straw4=straw4())
  for f in(potA,potB,potC,basket,citrus,bed4,bedT,bedP,rack4,pipe4,bhead,brush4,drain4,mark4,gap4,wheel4,vstU,vstD,dial4,need4,sock4,gauge4,tab1,tab2,drawer4,seed4,nurs4,cage4,cageP,nursP,bellk,pot4,fbase4,cloth4,wire4,shade4,cactA,cactB,lant4,handle4,latch4,doorL,doorR,gateS,gateX,stone4,bpost4,btn4,bot4,botP,arm4,lid4,spout4,barrow4,can4,bench4,sacks4): ML[f.__name__]=f()
  import tree4 as T4, tree4a as TA; ML['tread4']=grass4(77,7,.150,.034,.055,1); ML['lamp']=lamp4(); ML.update(cherry=TA.tree(11,'tier',uvs=CH,den=13.5),oak=TA.tree(1,'wide'),oak_b=TA.tree(2,'lean'),oak_c=TA.tree(6,'tall',den=13.),oakF=TA.tree(3,'wide',True),bushA=T4.bush4(41,BU),bushB=T4.bush4(42,FB+BU[:1])); ML.update(flW=flower4(1,0,.30,.125,6),flY=flower4(2,1,.26,.11,6),flP=flower4(3,2,.36,.11,6),flB=flower4(4,3,.24,.095,7),grass=grass4(1,13,.20,.032,.20,1),grassT=grass4(5,14,.52,.036,.075,2),grass_b=grass4(2,13,.235,.030,.23,1),mush=mush(1),pine=TA.pine2(1),pineF=TA.pine2(2,1),pineH=pineh4()); ML.update(tray4=tray4(),tray4a=tray4(1),leafp4=leaf1(),**{f'cup{k}':cup4(k) for k in range(4)}); import side4,belly4; ML.update(side4.all_()); ML.update(belly4.all_()); ML={k:(v.out() if hasattr(v,'out') else v) for k,v in ML.items()}; ML={k:(v if k in('oak','oak_b','oak_c','oakF','cherry','pine','pineF','bushA','bushB') else puffize(v)) for k,v in ML.items()}; from bl import ao; ao.apply(ML); pack(ML,OUT+'/own_models.bin')   # 支线道具在 side4.py
