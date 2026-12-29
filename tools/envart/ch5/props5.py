#!/usr/bin/env python3
"""第五章的全部道具和鼓肚兽 → props5.bin。st_* 是不动的（章节坐标，按地方合成一块），其余挂到会动的组上。尺寸跟灰盒一致。"""
from scipy.interpolate import CubicSpline as CS5
import numpy as np, os, sys, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from kit5 import *
OUT=os.environ.get('OUT','/home/claude/e5'); ML={}; pi=np.pi
DK,MD,LT,WG='#6a4a33','#8f6844','#b98d5f','#9b8a76'; RED='#b23a30'; CREAM='#f1e2c2'; BG,BY='#8fae58','#c6bb78'
ST={k:K(i+3) for i,k in enumerate(('path','mist','glade','lake','tree'))}
def fin(k,ground=0.,**a): return ao(k.out(),ground,**a)
def place(z,k,at,y=0.,R=None,ground=0.,**a):
  """先单独算遮蔽再放进一整块里"""
  m=fin(k,ground,**a); o=K(1); o.p=[m['p']];o.n=[m['n']];o.u=[m['u']];o.c=[m['c']];o.m=[m['m']];o.i=[m['i']];o.k=len(m['p']); ST[z].put(o,(at[0],y,at[1]),R)
def rock(k,c,r,col='#8d8a83',sides=11,seed=0,flat=.0):
  q=np.random.default_rng(abs(seed)+7); D=q.normal(size=(9,3)); D/=np.linalg.norm(D,axis=1)[:,None]; h=q.uniform(.72,1.,9); b=K(seed); b.ball((0,0,0),1.,STONE,col,sides); p=b.p[0]
  for d,l in zip(D,h): t=np.maximum(p@d-l,0); p-=t[:,None]*d*.92
  if flat: p[:,1]=np.minimum(p[:,1],flat)
  p*=np.asarray(r,float); i=b.i[0]; n=np.zeros_like(p); fn=np.cross(p[i[:,1]]-p[i[:,0]],p[i[:,2]]-p[i[:,0]]); [np.add.at(n,i[:,j],fn) for j in range(3)]; key=np.round(p,4); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); s=np.zeros((inv.max()+1,3)); np.add.at(s,inv,n); n=nz(s[inv]); n=n if np.sum(n*p)>0 else -n; b.n[0]=n; k.put(b,c); return k
def bamb(k,a,b,r,col=BG,sides=10,nodes=None,glow=0.,hollow=True,ref=(.3,.1,1.)):
  """竹竿：隔一段一个节，节上一圈浅色"""
  a,b=np.asarray(a,float),np.asarray(b,float)
  if r<.034: return k.tube([a,(a+b)/2,b],[r,r*.95,r],BAMB,col,min(sides,6),glow=glow,ref=ref,caps=(0,1))
  L=np.linalg.norm(b-a); m=nodes or max(2,int(round(L/.42))); d=(b-a)/L; T=[];R=[]
  for j in range(m): 
    for t,f in((0.,1.10),(.035,.985),(.5,.965),(.93,.985)): T.append((j+t)/m); R.append(r*f)
  T.append(1.);R.append(r*1.02); T=np.array(T); i0=len(k.c); k.tube(a+np.outer(T*L,d),np.array(R),BAMB,col,sides,glow=glow,ref=ref,capcol='#5d5a34' if hollow else col); f=np.tile([1.22,.62,.97,.93],m).tolist()+[1.05]; k.c[i0][:,:3]=np.clip(k.c[i0][:,:3]*np.repeat(f,min(sides,99)+1)[:,None],0,1); return k
def rope(k,pts,r,col='#c9a870',**a): return k.tube(pts,r,THATCH,col,6,**a)
def ringrope(k,c,R_,r,n=(0,1,0),col='#c9a870',turns=3,sides=14):
  n=nz(np.asarray(n,float)); u=nz(np.cross(n,[.2,.3,1.])); v=np.cross(n,u); a=np.linspace(0,6.283*turns,sides*turns+1); return rope(k,np.asarray(c,float)+np.outer(np.cos(a)*R_,u)+np.outer(np.sin(a)*R_,v)+np.outer((a/6.283-turns/2)*r*1.7,n),r,col)
def blossom(k,c,r,n,col='#f3a6bf',mat=PLAIN,glow=0.,core='#d9657f',a0=0.):
  """一朵平贴的五瓣樱花"""
  n=nz(np.asarray(n,float)); u=nz(np.cross(n,[.13,1,.21])); v=np.cross(n,u); c=np.asarray(c,float); T=np.array([0,.2,.45,.7,.9,.86,.9,.7,.45,.2]); Wd=np.array([0,.17,.33,.36,.20,0,-.20,-.36,-.33,-.17])
  for q in range(5): a=a0+q*1.2566+pi/2; d=u*np.cos(a)+v*np.sin(a); w=np.cross(n,d); k.poly([c+n*.002+(d*t+w*y)*r for t,y in zip(T,Wd)],n,mat,col,glow)
  a=np.arange(8)*.785; k.poly([c+n*.004+(u*np.cos(x)+v*np.sin(x))*r*.16 for x in a],n,mat,core,glow); return k
def lantern(k,c,R_,H,col='#f8ead0',glow=1.,n=9,kap='#4a342a',flower=True):
  """圆灯笼：纸一格一格鼓着，上下两个黑木圈"""
  P=[]; 
  for j in range(n*2+1): t=j/(n*2); P.append((R_*(.42+.58*np.sin(pi*(.12+.76*t))**.8)*(1. if j%2 else .965),(t-.5)*H))
  c=np.asarray(c,float); k.lathe(P,PAPER,col,18 if R_>.2 else 10,c,glow=glow); 
  for s in(-1,1): k.lathe([(0,s*H*.5),(R_*.50,s*H*.5),(R_*.52,s*H*.56),(R_*.44,s*H*.60),(0,s*H*.60)],PLAIN,kap,14 if R_>.2 else 7,c,sharp=(1,2,3))
  if flower: [blossom(k,c+np.array([np.cos(a),0,np.sin(a)])*R_*1.003,R_*.42,[np.cos(a),0,np.sin(a)],'#ef8fae',PAPER,glow*.6) for a in(.6,2.7,4.8)]
  return k
def thatch(k,W,D,y0,y1,rx,col='#a58a5c',th=.16,sag=.16):
  """草屋顶：四面坡，檐口厚、屋面微微往里弯；W/D 半宽半深，rx 屋脊半长"""
  def f(u,v,q,lift=0.):   # u 沿檐，v 从檐到脊
    e=[np.array([-W,0,D]),np.array([W,0,D]),np.array([W,0,-D]),np.array([-W,0,-D])]; r_=[np.array([-rx,0,0]),np.array([rx,0,0]),np.array([rx,0,0]),np.array([-rx,0,0])]
    a=e[q]+(e[(q+1)%4]-e[q])*u; b=r_[q]+(r_[(q+1)%4]-r_[q])*u; p=a+(b-a)*v; p[1]=y0+(y1-y0)*(v-sag*np.sin(pi*v))+lift+.10*(abs(u*2-1)**3)*(1-v)**2; return p
  for q in range(4): L=2*(W if q%2==0 else D); k.sheet(lambda u,v:f(1-u,v,q,th*(1-.35*v)) if False else f(u,v,q,th*(1-.35*v)),15,8,THATCH,col,False,size=(1.,1.)); k.u[-1]=np.stack([k.u[-1][:,1]*.5,k.u[-1][:,0]*L*.22],1); k.sheet(lambda u,v:f(u,v,q,0.),8,4,WOOD,'#7d5f42',False); k.n[-1]*=-1 if k.n[-1][:,1].mean()>0 else 1; i=k.i[-1]; k.i[-1]=i[:,::-1]; k.sheet(lambda u,v:f(u,0,q,th*v),15,2,THATCH,'#8d7448',True); k.u[-1]=np.stack([k.u[-1][:,1]*.2,k.u[-1][:,0]*L],1)
  return k
# ==================== 茶亭 ====================
h=K(11); 
for a in(-1.5,1.5):
  for b in(-1.5,1.5): rock(h,(a,.03,b),(.21,.12,.20),seed=int(a*3+b)); h.tube([[a,.08,b],[a,1.3,b],[a+.0,2.62,b]],[.092,.085,.082],WOOD,DK,10); h.beam([a,1.95,b],[a-np.sign(a)*.48,2.5,b],.07,.08,WOOD,DK); h.beam([a,1.95,b],[a,2.5,b-np.sign(b)*.48],.07,.08,WOOD,DK)
for s in(-1.5,1.5): h.beam([s,2.56,-1.95],[s,2.56,1.95],.13,.16,WOOD,MD); h.beam([-1.95,2.50,s],[1.95,2.50,s],.12,.15,WOOD,MD)
for i in range(9): x=-1.9+i*.475; h.beam([x,2.66,2.25],[x*.5,3.55,.1],.055,.07,WOOD,LT); h.beam([x,2.66,-2.25],[x*.5,3.55,-.1],.055,.07,WOOD,LT)
thatch(h,2.42,2.42,2.60,3.95,.62)
for s in(-1,1): bamb(h,[-.86,4.02-.05,s*.13],[.86,4.02-.05,s*.13],.055,BY,8)
h.tube([[-.80,4.02,0],[.80,4.02,0]],[.10,.10],THATCH,'#8d7448',8); [ringrope(h,[x,4.0,0],.19,.017,(1,0,0),'#5c4a36',2,12) for x in(-.55,0,.55)]
for j,(z0,sg) in enumerate(((1.52,1),(-1.52,-1))):     # 门帘：粉底白花，短短一截
  for q in range(4):
    x0=-1.36+q*.69; h.sheet(lambda u,v:[x0+u*.64,2.40-v*(.40+.03*np.sin(u*6)),z0+sg*(.03*np.sin(u*9+q)*v+.02)],7,5,CLOTH,'#e892aa',True,wind=lambda u,v:v*.5,size=(.64,.42)); blossom(h,[x0+.32,2.19,z0+sg*.075],.13,[0,0,sg],'#fff4f6',CLOTH,0,'#f6d9a0'); blossom(h,[x0+.32,2.19,z0-sg*.035],.13,[0,0,-sg],'#fff4f6',CLOTH,0,'#f6d9a0')
  bamb(h,[-1.45,2.42,z0+sg*.02],[1.45,2.42,z0+sg*.02],.024,BY,7)
for q,(a,b) in enumerate(((-.7,.8),(.8,.5),(.4,-.8))):  # 圆木凳加坐垫
  h.cyl([a,.0,b],[a,.32,b],.235,.225,BARK,'#7a5a45',14,capcol=LT,capmat=WOOD); h.lathe([(0,.325),(.215,.325),(.235,.35),(.235,.375),(.21,.40),(0,.405)],CLOTH,['#b8505f','#c9566d','#d8677c','#d8677c','#e0788c','#e0788c'][0],16,(a,0,b))
h.box((1.12,.40,-1.12),(.62,.05,.52),WOOD,MD,rot(.0)); [h.beam([1.12+x*.25,0,-1.12+z*.20],[1.12+x*.22,.385,-1.12+z*.17],.045,.045,WOOD,DK) for x in(-1,1) for z in(-1,1)]
h.lathe([(0,.43),(.075,.43),(.105,.48),(.10,.54),(.055,.585),(.03,.59),(0,.60)],CHINA,'#6f8f95',16,(1.02,0,-1.15)); h.ball((1.02,.612,-1.15),.016,CHINA,'#6f8f95',8); h.tube([[1.12,.50,-1.15],[1.17,.52,-1.15],[1.20,.565,-1.15]],[.018,.014,.010],CHINA,'#6f8f95',7); h.tube([[1.02-.085,.57,-1.15],[1.02-.09,.68,-1.15],[1.02,.715,-1.15],[1.02+.09,.68,-1.15],[1.02+.085,.57,-1.15]],.009,BAMB,BY,6)
for x,z in((1.30,-1.00),(1.32,-1.24),(1.12,-.96)): h.lathe([(0,.43),(.026,.43),(.040,.50),(.036,.50),(.022,.442),(0,.442)],CHINA,'#e8dcc8',12,(x,0,z),sharp=(1,2,3))
lantern(h,(0,2.12,0),.19,.34,'#fbeccf',.55); rope(h,[[0,2.32,0],[0,2.62,0]],.008,'#5c4a36')
place('path',h,(3.6,39.5))
# 树之间挂的一串串小灯笼
for sx in(-1,1):
  k=K(31+sx)
  for j in range(5):
    z0,z1=51-j*3.3,51-(j+1)*3.3; t=np.linspace(0,1,9); P=np.stack([0*t+.05*np.sin(t*9+j),3.02-.42*4*t*(1-t)+.06*np.sin(j*2.3+t),z0+(z1-z0)*t],1); rope(k,P,.011,'#6b4f3a',caps=(0,0))
    for q in(2,4,6): c=P[q]-[0,.20,0]; lantern(k,c,.115,.22,['#fbeccf','#f7c3cf','#fbeccf'][(q//2+j)%3],.30,6,flower=False); rope(k,[P[q],c+[0,.13,0]],.005,'#4a342a',caps=(0,0))
    bamb(k,[.0,-.2,z0],[0,3.12,z0],.045,BG,8); ringrope(k,[0,3.0,z0],.055,.010,turns=3)
  bamb(k,[0,-.2,51-16.5],[0,3.12,51-16.5],.045,BG,8); m=fin(k); o=K(1); o.p,o.n,o.u,o.c,o.m,o.i,o.k=[m['p']],[m['n']],[m['u']],[m['c']],[m['m']],[m['i']],len(m['p']); ST['path'].put(o,(sx*6.42,0,0))
# ==================== 雾林：三只风铃架 ====================
for b,(x,z) in enumerate(((-8,30),(9,24),(-4,16.5))):
  k=K(40+b); k.tube([[0,-.2,0],[.015,.9,0],[-.01,1.8,.01],[0,2.62,0]],[.085,.072,.066,.06],WOOD,DK,9); k.tube([[-.34,2.40,0],[.05,2.47,0],[.5,2.50,0],[.84,2.455,0]],[.034,.046,.042,.026],WOOD,DK,8); k.beam([.01,1.98,0],[.42,2.44,0],.04,.05,WOOD,MD); ringrope(k,[0,2.47,0],.088,.013,(.25,1,0)); ringrope(k,[.66,2.49,0],.050,.010,(1,0,0),turns=2)
  for q in range(5): a=q*1.26+b; rock(k,(np.cos(a)*.17,.03,np.sin(a)*.17),(.12,.10,.11),seed=q+b*7)
  for q in(-1,1):                                             # 小灯的木框和小屋顶（纸是会亮的那块，另外画）
    for w in(-1,1): k.beam([-.16+q*.105,2.06,w*.105],[-.16+q*.105,2.34,w*.105],.018,.018,WOOD,DK,.004)
  k.box((-.16,2.05,0),(.25,.022,.25),WOOD,DK,None,.004); k.lathe([(.23,2.345),(.21,2.375),(.09,2.42),(0,2.44)],WOOD,MD,4,(-.16,0,0),rot(pi/4),sharp=(1,2)); k.box((-.16,2.34,0),(.25,.02,.25),WOOD,DK,None,.004)
  place('mist',k,(x,z))
f=K(50); f.tube([[0,.13,0],[0,.02,0],[0,-.07,0]],.0085,PLAIN,'#6b4f3a',5); f.ball((0,-.065,0),.020,PLAIN,'#c9566d',8); f.tube([[0,-.10,0],[0,-.60,0]],.0045,PLAIN,'#6b4f3a',5); f.ball((0,-.325,0),.026,CHINA,'#ffffff',8)
f.sheet(lambda u,v:[(u-.5)*.135,-.585-v*.42,.012*np.sin(v*4)],3,6,PAPER,'#f7a9bd',True,wind=lambda u,v:v*.6); [blossom(f,[0.0+dx,-y,s*.010+.006*s],.040,[0,0,s],'#fff3f5',PLAIN,0,'#f0c060') for y,dx in((.68,-.02),(.80,.025),(.91,-.015)) for s in(-1,1)]; ML['furin']=fin(f,None,floor=.86)
g=K(51); t=np.linspace(.16,1,12); g.lathe([(.172*np.sin(q*1.98)**.85*(1+.03*q),-.075-.255*(1-np.cos(q*1.98))/(1-np.cos(1.98))) for q in t],CHINA,'#cfeef4',24); [blossom(g,np.array([np.cos(a),0,np.sin(a)])*.178+[0,y,0],.055,[np.cos(a),.12,np.sin(a)],'#f28dab') for a,y in((.4,-.22),(1.5,-.17),(2.6,-.24),(3.7,-.18),(5.,-.23))]; ML['furinG']=g.out(); ML['furinG']['c'][:,3]=1
pb=K(52); pb.box((0,0,0),(.19,.25,.19),PAPER,'#ffdf9e',None,.02,glow=1.); ML['bpaper']=pb.out(); ML['bpaper']['c'][:,3]=.95
# ---- 木门、竹篱笆、书架 ----
for sg,nm in((1,'gleafR'),(-1,'gleafL')):
  k=K(60+sg)
  for i in range(4): hh=1.86-(3-i)*.05+(-.08 if i==0 else 0); k.box((-sg*(.16+i*.31),hh/2+.06,0),(.29,hh,.075),WOOD,['#8f6a49','#a07a55','#86623f','#977150'][i],rot(0,0,.004*(i-1.5)),.014)
  for y in(.45,1.4):
    k.box((-sg*.62,y,.058),(1.16,.11,.045),WOOD,DK,None,.010); k.box((-sg*.62,y,-.058),(1.16,.11,.045),WOOD,DK,None,.010)
    for i in range(4): [k.lathe([(0,.012),(.013,.008),(.018,0)],BRASS,'#5a4a3a',8,(-sg*(.16+i*.31),y,s*.082),rot(0,s*pi/2,0)) for s in(-1,1)]
  k.beam([-sg*.12,.50,.058],[-sg*1.10,1.35,.058],.085,.04,WOOD,'#7a573b'); [k.lathe([(0,.02),(.035,.016),(.045,0)],BRASS,'#a5843f',12,(-sg*1.10,.98,s*.045),rot(0,s*pi/2,0)) for s in(-1,1)]; a=np.linspace(0,6.283,15); [k.tube(np.stack([-sg*1.10+np.cos(a)*.052,.935+np.sin(a)*.052,0*a+s*.072],1),.009,BRASS,'#b9954a',6,caps=(0,0)) for s in(-1,1)]; blossom(k,[-sg*.63,1.63,.042],.12,[0,0,1],'#f3b3c6',PLAIN); blossom(k,[-sg*.63,1.63,-.042],.12,[0,0,-1],'#f3b3c6',PLAIN); ML[nm]=fin(k)
k=K(63)
for s in(-1,1):
  k.tube([[s*1.25,-.2,0],[s*1.25,1.1,0],[s*1.25,2.12,0]],[.10,.092,.088],WOOD,DK,10); k.lathe([(.12,2.10),(.125,2.135),(.07,2.18),(0,2.20)],WOOD,MD,10,(s*1.25,0,0),sharp=(1,)); [ringrope(k,[s*1.25,y,0],.10,.013) for y in(.5,1.55)]; rock(k,(s*1.25,.02,.14),(.17,.12,.13),seed=s+3)
  for i in range(7): x=s*(1.25+.18+i*.18); bamb(k,[x,-.1,0],[x+.01*(i%3-1),1.52+(i*37%5)*.045,0],.072 if i%2 else .066,['#a3b566','#8fae58','#b8b06c'][i%3],9)
  for y in(.42,1.14): bamb(k,[s*1.33,y,.088],[s*2.60,y,.088],.030,BY,7); bamb(k,[s*1.33,y,-.088],[s*2.60,y,-.088],.030,BY,7); [ringrope(k,[s*(1.52+i*.36),y,0],.115,.009,(1,.2*(i%2-.5),0),'#4e3f30',2,12) for i in range(3)]
place('mist',k,(0,10)); k=K(65)
for q in(-.55,.55): k.beam([q,0,-.16],[q,.92,-.16],.10,.10,WOOD,DK); k.box((q,.05,-.05),(.13,.09,.72),WOOD,DK)
k.beam([-.55,.34,-.16],[.55,.34,-.16],.065,.085,WOOD,MD); T=rot(0,.62); C=np.array([0,.98,0]); tp=K(66); tp.box((0,-.05,0),(1.74,.065,1.08),WOOD,'#7c5638',None,.014); tp.box((0,.02,.525),(1.74,.10,.045),WOOD,DK,None,.012); tp.box((0,.002,-.02),(1.62,.045,.95),CLOTH,'#5a3322',None,.02); [tp.lathe([(0,.012),(.018,.008),(.024,0)],BRASS,'#b9954a',9,(x*.80,.022,-.02+z*.42)) for x in(-1,1) for z in(-1,1)]; k.put(tp,C,T); k.tube([[.70,.70,-.42],[.72,.98,-.60],[.74,1.10,-.72]],[.012,.010,.004],PLAIN,'#f4f0e6',6); k.lathe([(0,0),(.05,0),(.055,.05),(.03,.085),(.028,.10)],CHINA,'#3b4a5c',12,(-.70,.60,-.16)); place('mist',k,(3.5,13.1),R=rot(-.16))
# ==================== 三根音管、大鼓、青苔、实验桌 ====================
LEN=(3.,2.2,1.5); HANG=json.load(open(OUT+'/hang5.json'))
OFF=((-.95,0),(.9,-1e-9),(-.9,-.35))                    # 树干在音管的哪边（和 ch5_pipes.ts 里挂的位置一致）
for i,L in enumerate(LEN):
  k=K(70+i); bamb(k,[0,-L,0],[0,0,0],.165,'#c3b957',16,nodes=4-i if L>2 else 3,glow=1.); k.lathe([(.10,.012),(.155,.012),(.165,-.01)],BAMB,'#dcdcA8',16,glow=1.,sharp=(1,)); k.lathe([(0,-.02),(.115,-.02)],PLAIN,'#3b3a22',14)
  for y in(-.34,-L+.42): ringrope(k,[0,y,0],.180,.027,col='#cf3f35',turns=4)
  hH,hZ,hR,yw=HANG[i]; ax=np.array([np.cos(yw),0,-np.sin(yw)]); sd=np.array([np.sin(yw),0,np.cos(yw)]); top=np.array([0,hH,0])+sd*hZ; kn=hH-hR-.24      # 两股红绳从竹管上收拢打个结，再往上绕在横枝上
  for s in(-1,1): rope(k,[[s*.165,-.34,0],[s*.150,.10,0],[s*.03,kn,0]],.015,col='#cf3f35',caps=(0,0))
  for s in(-1,1): rope(k,[[0,kn,0],top*.5+np.array([0,kn*.5,0])+ax*s*.05-[0,.03,0],top-[0,hR+.004,0]+ax*s*.05+sd*s*hR*.5],.015,col='#cf3f35',caps=(0,0))
  ringrope(k,top,hR+.016,.0165,ax,col='#cf3f35',turns=5); k.ball(top-[0,hR+.02,0],.040,THATCH,'#cf3f35',9); [rope(k,[top-[0,hR+.03,0],top-[0,hR+.12,0]+sd*s*.05,top-[0,hR+.25,0]+sd*s*.045+ax*.02],.010,col='#cf3f35',caps=(0,0)) for s in(-1,1)]; k.ball((0,kn,0),.050,THATCH,'#cf3f35',10); rope(k,[[.0,-L+.02,0],[.0,-L-.16,0]],.014,col='#cf3f35',caps=(0,0)); k.box((0,-L-.34,0),(.13,.34,.008),PAPER,'#fff3ea',None,.0); k.ball((0,-L-.16,0),.030,THATCH,'#cf3f35',8)   # 底下挂一条白纸签，远远就看得见
  k.tube([[0,.0,0],[0,-.0,0]],.001,PLAIN,'#000000',3) if False else None; ML['pipe%d'%i]=fin(k,None)
k=K(75)
for j,(n_,R_,y0) in enumerate(((7,.36,-.06),(5,.24,.04))):
  for q in range(n_):
    a=q*6.283/n_+j*.4; d=np.array([np.cos(a),0,np.sin(a)]); w=np.cross(d,[0,1,0]); k.sheet(lambda u,v:d*(v*R_)+w*((u-.5)*R_*.92*np.sin(pi*np.clip(v*.86+.12,0,1)))+np.array([0,y0+.10*np.sin(v*2.2)-.17*v*v-.03*abs(u-.5)*2,0]),5,7,LEAF,['#5f9a3c','#4f8a36','#74ab45'][(q+j)%3],True,size=(.3,.36))
k.ball((0,.09,0),.035,PLAIN,'#6a4a33',8); ML['lidleaf']=fin(k,None)
def daiko(k,R_,L,at,ax,crest=True,seg=28):
  """横放的大鼓：朱红鼓身、两圈铜钉、牛皮鼓面、樱花纹"""
  t=np.linspace(-1,1,13); T=ax; k.lathe([(R_*(1.10-.10*q*q),q*L/2) for q in t],LACQ,RED,seg,at,T); 
  for s in(-1,1):
    k.lathe([(0,s*(L/2+.012)),(R_*.90,s*(L/2+.012)),(R_*.985,s*(L/2+.004)),(R_*1.012,s*(L/2-.03)),(R_*1.02,s*(L/2-.075))],SKIN,CREAM,seg,at,T,sharp=()); k.lathe([(R_*1.026,s*(L/2-.075)),(R_*1.03,s*(L/2-.13))],PLAIN,'#3a2620',seg,at,T)
    for q in range(26): a=q*6.283/26; p=np.array([np.cos(a)*R_*1.022,s*(L/2-.045),np.sin(a)*R_*1.022]); k.ball(np.asarray(at)+T@p,.021,BRASS,'#c9a24c',7)
    if crest: n=T@np.array([0,s,0]); blossom(k,np.asarray(at)+n*(L/2+.0145),R_*.52,n,'#e88aa6',SKIN,0,'#f6e6c0',.2); blossom(k,np.asarray(at)+n*(L/2+.017),R_*.34,n,'#f7c3d0',SKIN,0,'#c9566d',.2)
  return k
k=K(76); X=rot(0,pi/2); daiko(k,.72,.95,(0,1.15,0),X)
for s in(-1,1):
  k.sheet(lambda u,v:[s*(.60+.14*(1-v)**2),.10+v*.62,(u-.5)*.86*(1-.25*v)],3,5,WOOD,DK,True); k.beam([s*.70,.06,-.55],[s*.70,.06,.55],.15,.12,WOOD,DK,.02); k.beam([s*.68,.10,-.40],[s*.56,.72,-.30],.13,.12,WOOD,DK,.02); k.beam([s*.68,.10,.40],[s*.56,.72,.30],.13,.12,WOOD,DK,.02); k.lathe([(.055,0),(.055,.012)],BRASS,'#b9954a',12,(s*.80,1.2,0),rot(0,0,-s*pi/2)); a=np.linspace(0,6.283,17); k.tube(np.stack([0*a+s*.835,1.13+np.cos(a)*.075,np.sin(a)*.075],1),.012,BRASS,'#b9954a',6,caps=(0,0))
for z in(-.32,.32): k.beam([-.70,.16,z],[.70,.16,z],.09,.09,WOOD,MD,.014)
for q in(-1,1): k.cyl([-.28,.235,.18+q*.05],[.30,.235,.10+q*.05],.020,.024,WOOD,LT,8)
place('glade',k,(-11,-5))
MS=[(-12,5.6),(-14,5.9),(-16,6),(-18,5.9),(-19.7,5.4),(-19.9,3.9)]; k=K(78)
for j,(x,z) in enumerate(MS): q=np.random.default_rng(j); a=np.arange(23)*6.283/22; w=1+.10*np.sin(a*3+j)+.07*np.sin(a*5+j*2); k.lathe([(.86,-.03),(.80,.035),(.62,.075),(.34,.095),(0,.105)],MOSS,'#7fae3e',22,(x,0,z),star=None,glow=1.); p=k.p[-1]; r_=np.hypot(p[:,0]-x,p[:,2]-z); an=np.arctan2(p[:,2]-z,p[:,0]-x); f_=1+.11*np.sin(an*3+j)+.07*np.sin(an*5+j*2); p[:,0]=x+(p[:,0]-x)*f_; p[:,2]=z+(p[:,2]-z)*f_; [k.ball((x+np.cos(b)*c,.09,z+np.sin(b)*c),(.10,.045,.10),MOSS,'#9cc24a',8,glow=1.) for b,c in zip(q.random(5)*6.283,q.uniform(.1,.6,5))]
ML['mossrow']=k.out(); ML['mossrow']['c'][:,3]=.9
k=K(79); [rock(k,p_,r_,c_,13,s_,flat=f_) for p_,r_,c_,s_,f_ in(((-.10,.02,.02),(.36,.17,.29),'#a8a297',3,.70),((.33,.01,-.12),(.21,.13,.19),'#96918a',14,.74),((.24,.0,.25),(.15,.10,.13),'#b3ac9e',25,.8),((-.42,.0,-.24),(.13,.09,.11),'#8f8b84',36,.8),((-.45,-.01,.28),(.09,.06,.08),'#b0a99c',47,.8),((.52,-.01,.12),(.08,.06,.07),'#a39d92',58,.8))]; place('glade',k,(-9.5,.5))      # 一块大的带几块小的，半埋在路边
k=K(80)
for (x,z,a),i in(((-2.6,-15.4,.6),1),((-3.2,-19.6,2.2),0),((-7.6,-15.2,1.4),2)): d=np.array([-np.sin(a),0,np.cos(a)])*LEN[i]/2; bamb(k,np.array([x,.165,z])-d,np.array([x,.165,z])+d,.155,'#c6bb78',14,nodes=4-i)
ML['pipeG']=fin(k)
k=K(82); [k.box((0,.72,-.265+j*.177),(1.94,.055,.172),WOOD,['#a87f55','#b48b60','#9c744c','#ad845a'][j],None,.012) for j in range(4)]
for s in(-1,1): k.beam([s*.80,0,-.24],[s*.78,.69,-.22],.075,.075,WOOD,DK); k.beam([s*.80,0,.24],[s*.78,.69,.22],.075,.075,WOOD,DK); k.beam([s*.79,.62,-.28],[s*.79,.62,.28],.06,.07,WOOD,DK); k.beam([s*.79,.20,-.24],[s*.79,.20,.24],.045,.05,WOOD,DK)
k.beam([-.79,.20,0],[.79,.20,0],.05,.05,WOOD,DK); k.box((0,.770,.02),(1.36,.045,.24),WOOD,MD,None,.01)
for i,hh in enumerate((.8,.6,.4)): bamb(k,[-.5+i*.5,.78,.02],[-.5+i*.5,.76+hh,.02],.078,'#c3b957',14,nodes=2 if i<2 else 1); [k.lathe([(.083,y),(.083,y+.02)],PLAIN,c,14,(-.5+i*.5,0,.02)) for y,c in((.86,['#4f7fb8','#3f9a8a','#e0a03a'][i]),)]
k.sheet(lambda u,v:[.62+u*.30,.752+.004*np.sin(u*7),-.26+v*.22],5,3,PAPER,'#f6efdc',True); k.cyl([.60,.762,-.06],[.84,.762,-.10],.008,.008,PLAIN,'#d8803a',7); place('glade',k,(-1,-12.5))
# 石琴：木架加三块石头
k=K(84); 
for s in(-1,1): k.beam([-1.0,.30,s*.20],[1.0,.30,s*.20],.085,.10,WOOD,'#8a5a38',.018); k.box((s*.86,.13,0),(.13,.26,.62),WOOD,DK,None,.02); k.box((s*.86,.03,0),(.18,.06,.72),WOOD,DK,None,.016); rope(k,[[-.98,.365,s*.20],[.98,.365,s*.20]],.020)
k.beam([-.86,.14,0],[.86,.14,0],.06,.08,WOOD,DK); [k.lathe([(0,.36),(.03,.36),(.034,.385),(0,.40)],WOOD,LT,9,(x,0,0)) for x in(-.31,.31)]; [k.box((s*.99,.31,0),(.05,.13,.50),WOOD,MD,None,.02) for s in(-1,1)]; ML['hstand']=fin(k)
for i,d in enumerate((.62,.52,.42)): k=K(85+i); rock(k,(0,0,0),(.285,.078,d*.60),['#75838b','#7f8d92','#8b989b'][i],16,i+11,flat=.62); k.m[-1][:,1]=1; ML['hst%d'%i]=fin(k,None)
# ==================== 湖：灯、镜子、小鼓、树根桥 ====================
for j,(x,z) in enumerate(((4.6,-21.5),(12.55,-35.55),(-5.2,-44.2),(-4,-63.2))):
  k=K(90+j); rock(k,(0,.02,0),(.27,.13,.25),seed=j+20); k.tube([[0,0,0],[0,.92,0]],[.075,.062],WOOD,DK,9); k.box((0,.955,0),(.50,.05,.50),WOOD,DK,None,.014); [k.beam([a*.19,.98,b*.19],[a*.20,1.47,b*.20],.032,.032,WOOD,DK,.006) for a in(-1,1) for b in(-1,1)]; [k.beam([a*.195,1.22,-.19],[a*.195,1.22,.19],.016,.016,WOOD,DK,.003) for a in(-1,1)]; [k.beam([-.19,1.22,a*.195],[.19,1.22,a*.195],.016,.016,WOOD,DK,.003) for a in(-1,1)]
  k.lathe([(.50,1.47),(.505,1.50),(.30,1.60),(.13,1.71),(.0,1.75)],WOOD,'#6f5a4a',4,(0,0,0),rot(pi/4),sharp=(1,2,3)); k.ball((0,1.77,0),.036,WOOD,DK,8); place('lake',k,(x,z),R=rot(.2*j))
p=K(95); p.box((0,1.225,0),(.355,.47,.355),PAPER,'#ffe2a6',None,.03,glow=1.); [blossom(p,np.array([np.sin(a)*.1785,1.16+dy,np.cos(a)*.1785])+[np.cos(a)*dx,0,-np.sin(a)*dx],.07,[np.sin(a),0,np.cos(a)],'#f09ab4',PAPER,.6) for a in np.arange(4)*pi/2 for dx,dy in((-.06,-.08),(.07,.12))]; ML['lpaper']=p.out(); ML['lpaper']['c'][:,3]=.95
k=K(96); rock(k,(0,.02,0),(.34,.14,.28),seed=31); k.tube([[0,0,0],[0,.45,0],[0,.82,0]],[.085,.07,.075],WOOD,DK,10); [k.beam([0,.40,0],[s*.40,.80,0],.055,.06,WOOD,DK) for s in(-1,1)]; k.box((0,.81,0),(1.02,.07,.16),WOOD,MD,None,.018); place('lake',k,(8.2,-35))
k=K(97)
for x,y,w,hh in((0,.5,1.12,.13),(0,-.5,1.12,.13),(-.5,0,.13,.90),(.5,0,.13,.90)): k.box((x,y,0),(w,hh,.12),LACQ,'#8c4a32',None,.022)
[blossom(k,[a*.5,b*.5,s*.062],.062,[0,0,s],'#f3c2cf',PLAIN) for a in(-1,1) for b in(-1,1) for s in(-1,1)]; k.box((0,0,-.035),(.92,.92,.02),WOOD,'#5a4030',None,.004); a=np.linspace(0,pi,9); k.tube(np.stack([np.cos(a)*.18,.56+np.sin(a)*.12,0*a],1),.022,LACQ,'#8c4a32',7); ML['mhead']=fin(k,None)
CR=[[(-.44,.44),(.06,.44),(-.02,.20),(.05,-.04),(-.44,-.12)],[(.08,.44),(.44,.44),(.44,-.10),(.07,-.045),(.0,.20)],[(-.44,-.14),(.05,-.06),(.44,-.12),(.44,-.44),(-.44,-.44)]]
for i,P in enumerate(CR):
  k=K(98+i); P=np.array(P); c=P.mean(0); Q=c+(P-c)*.985; z=.012; k.poly([(x,y,z) for x,y in Q],(0,0,1),MIRROR,'#dff2f7'); k.poly([(x,y,-z) for x,y in Q],(0,0,-1),PLAIN,'#7a8a90')
  for j in range(5): a,b=Q[j],Q[(j+1)%5]; n=np.array([b[1]-a[1],-(b[0]-a[0]),0]); n=n if n[:2]@((a+b)/2-c)>0 else -n; k.raw([(*a,z),(*b,z),(*b,-z),(*a,-z)],nz(n+[0,0,.6]),[(0,0),(1,0),(1,1),(0,1)],[[0,1,2],[0,2,3]],'#ffffff',MIRROR)
  m=k.out(); fn=np.cross(m['p'][m['i'][:,1]]-m['p'][m['i'][:,0]],m['p'][m['i'][:,2]]-m['p'][m['i'][:,0]]); fl=np.sum(fn*m['n'][m['i'][:,0]],1)<0; m['i'][fl]=m['i'][fl][:,::-1]; ML['mgl%d'%i]=m; q=dict(m); q['p']=(m['p']-[*c,0])@rot(0,-pi/2).T*np.array([.62,1,.62]); q['n']=m['n']@rot(0,-pi/2).T; q['p'][:,1]+=.03; q['m']=m['m'].copy(); q['m'][:,1]=1; ML['shard%d'%i]=q
k=K(102); t=np.linspace(0,1,9); k.lathe([(.36+.06*q+.035*np.sin(pi*q),.30+.5*q) for q in t],LACQ,RED,22); k.lathe([(.425,.735),(.43,.80),(.415,.812)],SKIN,CREAM,22); k.lathe([(0,.30),(.36,.30)],WOOD,DK,16); [k.ball((np.cos(a)*.432,.765,np.sin(a)*.432),.016,BRASS,'#c9a24c',6) for a in np.arange(18)*6.283/18]
for i in range(3): a=i*2.1; k.beam([np.cos(a)*.40,0,np.sin(a)*.40],[np.cos(a)*.29,.40,np.sin(a)*.29],.07,.07,WOOD,DK,.014)
a=np.linspace(0,6.283,20); k.tube(np.stack([np.cos(a)*.335,0*a+.17,np.sin(a)*.335],1),.022,WOOD,MD,6,caps=(0,0)); ML['kdrum']=fin(k)
k=K(103); k.lathe([(0,.022),(.36,.022),(.408,.014),(.415,-.01)],SKIN,CREAM,22); blossom(k,[0,.024,0],.20,[0,1,0],'#eb93ad',SKIN,0,'#f6e6c0'); ML['kskin']=k.out(); ML['kskin']['c'][:,3]=1
seg=lambda a,ra,b,rb:(lambda d,u:(np.array(a)+u*ra,np.array(b)-u*rb))(np.linalg.norm(np.array(b)-np.array(a)),(np.array(b)-np.array(a))/np.linalg.norm(np.array(b)-np.array(a)))
I1,I2=(10,-34),(-8,-46); RD=[seg((3,-24),0,I1,3.5),seg(I1,3.5,I2,4.5),seg(I2,4.5,(-2,-62),0)]
for q,(a,b) in enumerate(RD):
  L=np.linalg.norm(b-a)+.9; k=K(110+q); r=np.random.default_rng(q+5); t=np.linspace(0,1,int(L*2)+2)
  for j in range(10):
    x0=-1.02+j*.227; R_=r.uniform(.12,.165); P=np.stack([x0+.10*np.sin(t*L*.9+j*1.9)+.05*np.sin(t*L*2.1+j),-R_*.80-.02+.02*np.sin(t*L*1.7+j*2.4)-.55*(np.clip(.06-t,0,1)+np.clip(t-.94,0,1))*3,(t-.5)*L],1); k.tube(P,R_*(1+.18*np.sin(t*L*1.3+j)),BARK,['#7a5f4c','#6f5546','#86694f'][j%3],8,caps=(0,0),flat=1.)
  for s in(-1,1): P=np.stack([s*(1.12+.07*np.sin(t*L*.8+s)),.10+.07*np.sin(t*L*1.1+s*2)-.9*(np.clip(.05-t,0,1)+np.clip(t-.95,0,1))*3,(t-.5)*L],1); k.tube(P,.135+.03*np.sin(t*L*1.6),BARK,'#6b5142',9,caps=(0,0)); P2=np.stack([s*(1.13+.17*np.sin(t*L*1.9)),.16+.13*np.cos(t*L*1.9)-.9*(np.clip(.05-t,0,1)+np.clip(t-.95,0,1))*3,(t-.5)*L],1); k.tube(P2,.05,BARK,'#8b6f55',6,caps=(0,0))
  for j in range(int(L/.75)): z=-L/2+.55+j*.75; w=r.uniform(-.25,.25); u=np.linspace(-1,1,7); k.tube(np.stack([u*1.10,.030+.03*np.cos(u*3+j),z+u*w],1),.052,BARK,'#8b6f55',6)
  for j in range(int(L*3)): k.ball((r.uniform(-1.1,1.1),.0,r.uniform(-L/2+.4,L/2-.4)),(r.uniform(.06,.14),.03,r.uniform(.06,.14)),MOSS,'#86aa42',8)
  ML['rb%d'%q]=fin(k,None)
# ==================== 巨树岛：竹管架、水琴窟、赏花席、刻字石、树枝桥 ====================
for j,(nm,hh,y0) in enumerate((('bpipeL',2.6,.20),('bpipeR',1.7,.25))): k=K(120+j); bamb(k,[0,y0,0],[0,y0+hh,0],.17,'#c3b957',16,nodes=4-j,glow=1.); k.lathe([(0,y0+hh-.02),(.115,y0+hh-.02)],PLAIN,'#3b3a22',14); k.lathe([(.11,y0+hh+.012),(.16,y0+hh+.012),(.17,y0+hh-.01)],BAMB,'#d8cf96',16,glow=1.,sharp=(1,)); ML[nm]=fin(k)
for j,(x,z) in enumerate(((-7,-71.5),(7.4,-71.6))):
  k=K(122+j); k.box((0,.13,0),(.78,.26,.56),WOOD,DK,None,.03); k.box((0,.29,0),(.62,.07,.44),WOOD,MD,None,.015); [k.beam([s*.25,.28,0],[s*.25,1.02,0],.07,.09,WOOD,DK) for s in(-1,1)]; k.beam([-.30,.86,-.02],[.30,.86,-.02],.05,.07,WOOD,MD); ringrope(k,[0,.94,0],.188,.020,col='#c2453a',turns=4); [rock(k,(q*.44,.03,.2*q),(.14,.10,.12),seed=q+40) for q in(-1,1)]; place('tree',k,(x,z))
k=K(125); rock(k,(0,.12,0),(.60,.24,.56),'#8f8f88',16,9,flat=.80); k.lathe([(.40,.318),(.37,.325),(.33,.26),(.18,.20),(0,.19)],STONE,'#6d7270',20,sharp=(1,)); k.lathe([(0,.285),(.352,.285)],CHINA,'#4f8a92',20)
for q in range(13): a=q*.4833; rock(k,(np.cos(a)*.78,.03,np.sin(a)*.76),(.12,.075,.10),['#b5b0a4','#8f8f88','#c9c4b6'][q%3],8,q+50)
bamb(k,[.62,-.1,-.05],[.62,.92,-.05],.055,BG,9); bamb(k,[.74,.80,-.05],[.10,.62,.0],.036,BY,9); bamb(k,[-.42,.36,-.30],[.30,.36,.34],.016,BY,7); k.lathe([(0,0),(.055,0),(.058,.085),(.05,.085),(.048,.01),(0,.01)],BAMB,BY,12,(-.40,.345,-.28)); place('tree',k,(-11.5,-65))
k=K(126); q_=np.random.default_rng(2); k.sheet(lambda u,v:[(u-.5)*4.1,.030+.012*np.sin(u*13)*np.sin(v*11)+.03*np.exp(-((u-.96)*22)**2),(v-.5)*3.1],19,15,CLOTH,'#c8414b',False,size=(4,3)); k.sheet(lambda u,v:[(u-.5)*3.5,.046+.012*np.sin(u*11+.6)*np.sin(v*9),(v-.5)*2.5],17,13,THATCH,'#e6dbae',False,size=(3.5,2.5)); [k.sheet(lambda u,v:[(u-.5)*3.5,.052+.012*np.sin(u*11+.6)*np.sin(v*9),s*(1.20+v*.08)],17,2,CLOTH,'#4f6a52',False) for s in(-1,1)]
k.box((0,.23,0),(1.02,.05,.62),LACQ,'#7a3226',None,.018); [k.box((a*.40,.12,b*.22),(.07,.19,.07),LACQ,'#5f261d',None,.014) for a in(-1,1) for b in(-1,1)]
for j in range(3): x=-.30+j*.14; k.cyl([x,.262,.12],[x+.02,.41,-.20],.006,.006,WOOD,LT,6); [k.ball((x+.0045*(w+1)*1.1,.283+.036*w*1.15,.075-.078*w),.036,CHINA,c,10) for w,c in enumerate(('#9fc06a','#fffaf0','#f59ab8'))]
k.box((.26,.275,.10),(.30,.05,.22),LACQ,'#2a1c1c',None,.014); [k.ball((.17+(w%3)*.09,.315,.05+(w//3)*.10),(.036,.030,.040),PLAIN if w%2 else CHINA,c,8) for w,c in enumerate(('#fffaf0','#e8823a','#6fae4a','#f4c542','#fffaf0','#d8485a'))]; [k.lathe([(0,.258),(.030,.258),(.046,.33),(.041,.33),(.026,.268),(0,.268)],CHINA,c,12,(x,0,z),sharp=(1,2,3)) for x,z,c in((.02,-.17,'#e8dcc8'),(.14,-.20,'#a9c0c4'),(.40,-.16,'#e8dcc8'))]; [k.box((x,.075,z),(.52,.07,.50),CLOTH,c,rot(a),.03) for x,z,a,c in((-1.25,.72,.2,'#e8a13c'),(1.15,.78,-.2,'#e58aa3'),(-1.25,-.75,-.15,'#7fa6b8'),(1.15,-.72,.1,'#9ab86a'))]
u0=np.array([1.72,0,-1.22]); T=rot(0,.16,.10); um=K(127); um.cyl([0,-.1,0],[0,2.62,0],.030,.022,BAMB,BY,9); N_=24
for q in range(N_):                                        # 大红纸伞
  a0,a1=q*6.283/N_,(q+1)*6.283/N_
  for j,(r0,r1,y0,y1,c) in enumerate(((.05,.62,2.62,2.46,'#c03a3a'),(.62,.80,2.46,2.40,'#e2c9a6'),(.80,1.50,2.40,2.08,'#c03a3a'))): um.sheet(lambda u,v:(lambda r_,a,y:[np.cos(a)*r_,y-.018*np.sin(pi*u),np.sin(a)*r_])(r0+(r1-r0)*v,a0+(a1-a0)*u,y0+(y1-y0)*v),3,3,PAPER,c,True)
  um.beam([np.cos(a0)*.06,2.59,np.sin(a0)*.06],[np.cos(a0)*1.50,2.055,np.sin(a0)*1.50],.012,.014,BAMB,BY,.002); um.beam([np.cos(a0)*.04,2.02,np.sin(a0)*.04],[np.cos(a0)*.80,2.35,np.sin(a0)*.80],.009,.009,BAMB,'#d8a24a',.002)
um.lathe([(.075,2.60),(.05,2.68),(.0,2.74)],PLAIN,'#3a2620',12); um.lathe([(.05,2.0),(.055,2.05)],PLAIN,'#3a2620',12); k.put(um,u0,T); rock(k,u0+[0,.03,0],(.24,.13,.22),seed=61); rock(k,u0+[.2,.02,.12],(.15,.10,.14),seed=62); place('tree',k,(11,-64.7),cell=.045)
k=K(130); rock(k,(0,.0,0),(.66,.86,.25),'#9aa09c',20,21); rock(k,(-.42,-.55,.16),(.30,.20,.24),seed=71); rock(k,(.44,-.56,.10),(.26,.18,.22),seed=72); k.sheet(lambda u,v:(lambda y:[(u-.5)*.84*(1-.55*np.clip((v-.55)/.45,0,1)**2.6),y,.258+.004*np.sin(pi*u)])((v-.5)*.94+.06),12,14,STONE,'#a4aaa4',False); _b=np.linspace(0,1,15); _e=lambda sg:[[sg*.42*(1-.55*np.clip((q-.55)/.45,0,1)**2.6),(q-.5)*.94+.06,.262] for q in _b]; k.tube(np.array(_e(-1)+_e(1)[::-1]),.011,STONE,'#767d79',5)   # 磨平的一面顺着石头的形状，边上刻一圈浅槽
nt=[(-.26,.26,0),(-.06,.34,1),(.16,.22,0)]; 
for x,y,w in nt: k.ball((x,y,.268),(.055,.042,.012),PLAIN,'#d8a83a',12,rot(0,0,.4),glow=1.); k.box((x+.047,y+.10,.266),(.014,.20,.010),PLAIN,'#d8a83a',None,.003,glow=1.); k.box((x+.08,y+.185,.266),(.07,.018,.010),PLAIN,'#d8a83a',rot(0,0,-.5),.003,glow=1.)
a=np.linspace(0,1,24); [k.tube(np.stack([(a-.5)*.62,-.03-j*.11+.018*np.sin(a*25+j*2),0*a+.266],1),.0085,PLAIN,'#d8a83a',5,glow=1.) for j in range(4)]; ML['nstone']=fin(k,None)
# 灯笼上盖着的大叶子：八片宽叶从顶上披下来，腰上扎一圈草绳（踢开以后整个不见）
k=K(136); r=np.random.default_rng(8)
for q in range(11):
  a0=q*.785+(.39 if q>7 else 0)+r.uniform(-.08,.08); o0=.0 if q<8 else .03; ln=r.uniform(.90,1.06); rad=lambda v,o0=o0:.05+o0+.36*np.sin(min(1.,v*1.25)*pi/2)-.03*max(0,v-.8)*5
  k.sheet(lambda u,v,a0=a0,ln=ln,rad=rad:(lambda a,rr:[np.cos(a)*rr,.33-.70*ln*v**1.55+.012*np.sin(v*9)-.03*abs(u-.5)*2,np.sin(a)*rr])(a0+(u-.5)*1.02*np.sin(pi*np.clip(v*.80+.14,0,1))**.8,rad(v)+.022*np.cos((u-.5)*pi)+(u-.5)*.03),9,12,LEAF,['#3b6426','#48752e','#315820','#557f33'][q%4],True)
a=np.linspace(0,6.283,26); k.tube(np.stack([np.cos(a)*.415,0*a+.03+.008*np.sin(a*3),np.sin(a)*.415],1),.013,ROPE5 if 'ROPE5' in globals() else PLAIN,'#c9a86a',6); ML['lwrap']=fin(k,None)
k=K(131); t=np.linspace(0,1,10); k.lathe([(.05+.17*q**.7+.05*q**4,.17-.36*q) for q in t],LEAF,[tuple(hx('#ef7fa3')*(1-q)+hx('#ffe3ea')*q) for q in t],30,star=lambda a:1+.10*np.cos(a*5),glow=1.); k.lathe([(.045+.165*q**.7+.045*q**4,.165-.35*q) for q in t],LEAF,'#ffd9e4',30,star=lambda a:1+.10*np.cos(a*5),glow=1.); i=k.i[-1]; k.i[-1]=i[:,::-1]; k.n[-1]*=-1; k.ball((0,-.10,0),.030,BRASS,'#f4c542',9,glow=1.); (lambda P_,r_:(lambda t_:k.tube(np.stack([CS5(range(8),np.array(P_)[:,j])(t_) for j in range(3)],1),np.interp(t_,range(8),r_),PLAIN,'#6f8f3a',8))(np.linspace(0,7,34)))([[.86,-1.95,-.40],[.90,-1.20,-.36],[.88,-.45,-.30],[.74,.16,-.20],[.46,.50,-.10],[.17,.52,-.02],[.02,.36,0],[0,.16,0]],[.040,.036,.032,.027,.022,.017,.013,.013]); [k.sheet(lambda u,v,y0=y0,sg=sg:[.89+sg*(v*.42),y0+.34*v-.36*v*v,-.34+(u-.5)*.20*np.sin(pi*(v*.90+.05))],5,8,LEAF,'#7fa546',True) for y0,sg in((-1.45,1),(-1.05,-1),(-.70,1))]; [k.sheet(lambda u,v:[.02+d*(v*.13),.24+.05*v-.05*v*v*2,(u-.5)*.07*np.sin(pi*(v*.9+.08))],3,5,LEAF,'#8a7a3c',True) for d in(-1,1)]; ML['hchime']=fin(k,None)
k=K(133); k.lathe([(0,-.08),(.085,-.08),(.115,.05),(.135,.05),(.135,.085),(.118,.085),(.112,.065),(0,.065)],PLAIN,'#c8693a',18,sharp=(1,2,3,4,5,6)); k.lathe([(0,.074),(.11,.066)],MOSS,'#5a4028',14); k.tube([[0,.06,0],[.006,.15,0],[0,.255,0]],[.011,.009,.007],PLAIN,'#6f9a3a',6)
lf=lambda k,d,L,y,c:k.sheet(lambda u,v:np.array([0,y,0])+np.array(d)*(v*L)+np.cross(d,[0,1,0])*((u-.5)*L*.62*np.sin(pi*np.clip(v*.88+.08,0,1)))+np.array([0,.055*np.sin(v*2.6)-.02*abs(u-.5)*2,0]),5,7,LEAF,c,True)
lf(k,(1,0,0),.15,.245,'#7dbb4e'); lf(k,(-1,0,0),.15,.245,'#6fae4a'); ML['spot']=fin(k,None); k=K(134); lf(k,(0,0,1),.14,-.035,'#9ad065'); ML['sleaf']=k.out(); ML['sleaf']['c'][:,3]=1
# 树枝桥：一根从巨树那边伸来的大树枝，踏面磨平了，两边小枝当扶手
a,b=np.array([9.5,0,-82.4]),np.array([20,3.2,-86.6]); k=K(135); t=np.linspace(-.10,1.06,22); d=nz((b-a)*[1,0,1]); w=np.cross([0,1,0],d); C=a+np.outer(t,b-a); C[:,1]=np.maximum(C[:,1],-.3)*1.; 
def deck(u,v):
  i=v*21; j=min(int(i),20); c=C[j]+(C[j+1]-C[j])*(i-j); an=u*6.2831853; R1=1.18*(1+.05*np.sin(v*17)); y=.62*np.sin(an); return c+w*np.cos(an)*R1+np.array([0,(min(y,.02)+.018*np.sin(u*40+v*30)*(y>0))-.02,0])
k.sheet(deck,33,44,BARK,'#80654f',True,size=(6,11))
r=np.random.default_rng(6)
for s in(-1,1):
  tt=np.linspace(0,1,20); P=a+np.outer(tt,b-a)+np.outer(s*(1.16+.06*np.sin(tt*14+s)),w); P[:,1]+=.72+.07*np.sin(tt*9+s)-.7*np.clip(.07-tt,0,1)*14; k.tube(P,.050-.012*tt,BARK,'#74594a',7)
  for j in range(9): q=a+(b-a)*(.07+j*.108)+w*s*1.14; k.tube([q-[0,.12,0],q+w*s*.05+[0,.35,0],q+[0,.76,0]],[.055,.042,.034],BARK,'#74594a',7,caps=(0,0))
for j in range(34): k.beam(a+(b-a)*(.02+j*.0285)-w*(1.02+.05*np.sin(j*3))+[0,.022,0],a+(b-a)*(.02+j*.0285)+w*(1.02+.06*np.sin(j*2))+[0,.022+.01*np.sin(j*5),0],.235,.045,WOOD,['#8f7050','#7f6246','#9b7b58'][j%3],.012)
for j in range(30): v=r.random(); q=a+(b-a)*v+w*r.choice([-1,1])*r.uniform(.85,1.12); k.ball(q-[0,.02,0],(r.uniform(.08,.2),.035,r.uniform(.08,.2)),MOSS,'#86aa42',8)
ML['exitbr']=fin(k,None)
# ==================== 矮竹篱、踏脚石 ====================
def yotsu(x0,z0,x1,z1,hh=.72):
  k=K(int(abs(x0*7+z0*3))+1); L=np.hypot(x1-x0,z1-z0); m=max(1,int(round(L/1.15))); P=lambda t,y:np.array([x0+(x1-x0)*t,y,z0+(z1-z0)*t]); n=nz(np.cross(P(1,0)-P(0,0),[0,1,0]))
  for i in range(m+1): k.tube([P(i/m,-.15),P(i/m,hh+.08)],[.042,.038],WOOD,DK,8)
  for y in(.22,.46,.68): bamb(k,P(0,y)+n*.035,P(1,y)+n*.035,.018,BY,6,nodes=int(L*1.6)+1)
  for i in range(m*4): 
    if i%4: bamb(k,P(i/m/4,.0)-n*.0,P(i/m/4,hh+.02*(i%3)),.016,BG,6,nodes=2); 
  for i in range(m+1): [ringrope(k,P(i/m,y),.050,.007,(0,1,0),'#3f3328',2,8) for y in(.22,.68)]
  return k
for z,(x0,z0,x1,z1) in(('glade',(-23.3,-6.4,-23.3,6.4)),('glade',(23.3,-6.4,23.3,6.4)),('glade',(-8.5,-22.9,-8.5,-13)),('glade',(8.5,-22.9,8.5,-9.2)),('tree',(-13.4,-84,-13.4,-68)),('tree',(13.4,-81.6,13.4,-68.4))): k=yotsu(x0,z0,x1,z1); place(z,k,(0,0))
for k_,v in ST.items(): ML['st_'+k_]=v.out()
# ==================== 鼓肚兽：距离场捏出来 ====================
from skimage import measure; import fast_simplification as fs
def E(p,c,r,R=None): r=np.broadcast_to(np.asarray(r,float),(3,)); q=(p-np.asarray(c)); q=q if R is None else q@R; k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/r**2,axis=-1); return k0*(k0-1)/np.maximum(k1,1e-9)
def sm(a,b,k): h=np.clip(k-np.abs(a-b),0,None)/k; return np.minimum(a,b)-h*h*k*.25
def sculpt(f,lo,hi,h,tri,colf,nm,aof=None):
  ax=[np.arange(a,b+h,h) for a,b in zip(lo,hi)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); F=f(G); v,fa,_,_=measure.marching_cubes(F,0.,spacing=(h,)*3); v=v+[a[0] for a in ax]; v,fa=fs.simplify(v.astype(np.float32),fa.astype(np.int32),target_count=tri); v=v.astype(float); e=.004; n=nz(np.stack([f(v+np.eye(3)[i]*e)-f(v-np.eye(3)[i]*e) for i in range(3)],-1)); fn=np.cross(v[fa[:,1]]-v[fa[:,0]],v[fa[:,2]]-v[fa[:,0]]); fl=np.sum(fn*n[fa].sum(1),1)<0; fa=fa.copy(); fa[fl]=fa[fl][:,::-1]; a=sum(np.clip(f(v+n*s)/s,0,1)*w for s,w in((.05,.3),(.12,.4),(.28,.3))); a=a*np.clip(.55+v[:,1]*1.1,.5,1) if aof is None else a*aof(v); c,m=colf(v,n); M=dict(p=v,n=n,u=v[:,:2]*0,c=np.concatenate([c,np.clip(.25+.75*a,0,1)[:,None]],1),m=m,i=fa); ML[nm]=M; print(nm,len(fa))
FURC,CRM,CHK=hx('#a5805f'),hx('#f6e8cf'),hx('#e89a8c'); S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def body(p):
  d=sm(E(p,(0,.41,-.01),(.50,.41,.47)),E(p,(0,.66,.02),(.415,.36,.385)),.22); d=sm(d,E(p,(0,.635,.33),(.135,.095,.10)),.10)
  for s in(-1,1): d=sm(d,E(p,(s*.20,.60,.27),(.13,.11,.12)),.09); d=sm(d,E(p,(s*.25,.075,.27),(.135,.085,.20)),.05); d=sm(d,E(p,(s*.17,.835,.27),(.085,.030,.06)),.05)
  return sm(d,E(p,(0,.27,-.50),(.17,.155,.15)),.05)
def bcol(v,n):
  b=S(.36,.29,np.hypot(v[:,0]*1.0,(v[:,1]-.36)*1.02))*S(.10,.22,v[:,2]); fc=S(.20,.11,np.hypot(v[:,0]*.82,(v[:,1]-.62)*1.35))*S(.20,.30,v[:,2]); ck=np.maximum(*[S(.085,.03,np.hypot(v[:,0]-s*.265,v[:,1]-.62)) for s in(-1,1)])*S(.15,.22,v[:,2]); rg=np.exp(-((np.hypot(v[:,0],(v[:,1]-.36)*1.02)-.315)/.018)**2)*S(.10,.22,v[:,2]); c=FURC*(1-.18*S(.75,.98,v[:,1]))[:,None]; w=np.maximum(b,fc)[:,None]; c=c*(1-w)+CRM*w; c=c*(1-.35*rg[:,None])+hx('#7a5a40')*.35*rg[:,None]; c=c*(1-.55*ck[:,None])+CHK*.55*ck[:,None]; tl=S(.21,.14,np.linalg.norm((v-[0,.27,-.53])*[1,1,1],axis=1))[:,None]; c=c*(1-tl)+hx('#fbf1dc')*tl; st=sum(np.exp(-((v[:,1]-y_-.05*np.abs(v[:,0])*3)/.030)**2) for y_ in(.52,.66,.80))*S(.06,-.10,v[:,2])*S(.30,.16,np.abs(v[:,0])); c=c*(1-.42*np.clip(st,0,1)[:,None]); m=np.zeros((len(v),4)); m[:,0]=FUR/255; m[:,2]=1-.70*np.maximum(np.maximum(b*.6,fc),ck); m[:,1]=0; return c,m
sculpt(body,(-.62,-.06,-.66),(.62,1.10,.62),.022,4200,bcol,'bbody')
paw=lambda p:sm(E(p,(0,0,0),(.108,.095,.118)),E(p,(0,.045,-.20),(.098,.095,.24)),.12); sculpt(paw,(-.16,-.14,-.50),(.16,.2,.16),.014,700,lambda v,n:(np.tile(FURC*.94,(len(v),1)),np.tile([FUR/255,0,.8,0],(len(v),1))),'bpaw',lambda v:1)
ear=lambda p:np.maximum(sm(E(p,(0,.27,0),(.165,.31,.075)),E(p,(0,.03,0),(.085,.09,.07)),.08),-E(p,(0,.27,.085),(.115,.235,.062)))
def ecol(v,n): t=S(.02,.05,.06-E(v,(0,.27,.085),(.115,.235,.062)))*S(-.02,.03,v[:,2]); t=S(.012,-.004,np.abs(E(v,(0,.27,.085),(.115,.235,.062))))*1.; c=FURC*(1-t[:,None])+hx('#f0b3a6')*t[:,None]; m=np.zeros((len(v),4)); m[:,0]=FUR/255; m[:,1]=.35+.65*t; m[:,2]=1-.85*t; return c,m
sculpt(ear,(-.22,-.10,-.13),(.22,.62,.15),.014,1100,ecol,'bear',lambda v:1)
k=K(140); k.ball((0,0,0),(.060,.068,.044),CHINA,'#231a18',14); k.ball((.016,.020,.030),(.014,.015,.008),PAPER,'#ffffff',8,glow=1.); k.ball((-.014,-.016,.032),(.007,.007,.005),PAPER,'#ffffff',6,glow=1.); ML['beye']=k.out(); ML['beye']['c'][:,3]=1
k=K(141); a=np.linspace(-.05,pi+.05,11); k.tube(np.stack([np.cos(a)*.066,-np.sin(a)*.034,.012+.012*np.sin(a)],1),np.sin(np.linspace(.35,pi-.35,11))*.0150,PLAIN,'#2a1d19',6); [k.tube([[s*.050,.0,.012],[s*.068,.006,.008]],[.007,.003],PLAIN,'#2a1d19',5) for s in(-1,1)]; ML['bshut']=k.out(); ML['bshut']['c'][:,3]=1
zs=lambda x,y:(lambda z:float(z[np.argmin(np.abs(body(np.stack([0*z+x,0*z+y,z],1))))]))(np.linspace(.15,.62,470))   # 脸的表面在哪
print('眼睛表面 z',round(zs(.165,.752),3),'鼻子',round(zs(0,.675),3))
k=K(142); z0=zs(0,.675); k.ball((0,.675,z0+.012),(.050,.036,.030),CHINA,'#3a2522',12); a=np.linspace(pi*1.05,pi*1.95,9); [k.tube(np.array([[x,y,zs(x,y)+.020] for x,y in zip(s_*.042+np.cos(a)*.042,.632+np.sin(a)*.024)]),.0075,PLAIN,'#5a3a30',5) for s_ in(-1,1)]; [k.ball((s_*.25+j*.060,.055,.478-.03*abs(j)),(.030,.034,.026),PLAIN,'#d3a08a',8) for s_ in(-1,1) for j in(-1,0,1)]; ML['bface']=k.out(); ML['bface']['c'][:,3]=1
# 脸、眼睛并进身体一起画：第三个通道 0.01 = 脸，0.03 = 睁着的眼，0.06 = 闭着的眼（着色器按睡没睡收起一种）
def merge(L):
  off=0; R={q:[] for q in 'pnucmi'}
  for m,at,v in L:
    for q in 'pnucm': R[q].append(m[q].copy())
    R['p'][-1]=R['p'][-1]+np.asarray(at,float)
    if v is not None: R['m'][-1][:,2]=v
    R['i'].append(m['i']+off); off+=len(m['p'])
  return {q:np.concatenate(R[q]) for q in R}
ez=zs(.165,.752); print('body merged'); ML['bbody']=merge([(ML['bbody'],(0,0,0),None),(ML.pop('bface'),(0,0,0),.01)]+[(ML['beye'],(s_*.165,.752,ez-.002),.03) for s_ in(-1,1)]+[(ML['bshut'],(s_*.165,.752,ez+.032),.06) for s_ in(-1,1)]); ML.pop('beye'); ML.pop('bshut')
save(OUT+'/props5.bin',ML)
