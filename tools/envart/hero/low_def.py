#!/usr/bin/env python3
"""通用精修的矮植物：灌木 3 种、蕨 1 种（两个样子）、藤 3 种。都带远模，一章里会摆上千丛，面数压得很低。
shrA「团」：几个大小不一的鼓包并成一丛，阔叶（贴图用 hero_leaf）；shrC「散」：一把细枝往外弯，叶子松（hero_leaf）
shrB「圆」：矮、密，圆叶一簇簇，shrBf 上面开小花（hero_low）；fernA：一圈叶子往外拱，叶尖垂下来，中间两根卷芽
vineA「帘」：从崖沿、门顶垂下来的一片，长短不齐；vineB「贴墙」：贴着墙的一片；vineC「条」：单独几根长藤
顶点色同 trees_def：R 天光遮蔽，G 摇摆，B 随机，A 255=叶 0=木。藤的原点在顶上，朝 +z，往下垂；别的原点在脚下。
用法：python3 low_def.py → site/models/hero_v1/low.wasm（hero_low 贴图的）和 shrub.wasm（hero_leaf 贴图的）"""
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import heropack, trees_def as TD
from trees_def import M,tube,nz,cell,sdf,grad,FIB
from scipy.spatial import ConvexHull
FROND,STRAND,ROUND,IVY,BLOOM,CARP=cell(0,0,320,1024,2),cell(320,0,192,1024,2),cell(512,0,512,512),cell(512,512,384,384),cell(896,512,128,128,2),cell(896,640,128,128,2)
Q4=np.array([[-1,-1],[1,-1],[1,1],[-1,1.]])
def quad(m,o,X,Y,w,h,kind,n,ao,wind,rnd,bend=.12,flat=False):
  """一张叶簇：中间鼓一点（4 面）；flat = 只要 2 面"""
  fc=np.cross(X,Y); un,vn=(kind[0]+kind[2])/2,(kind[1]+kind[3])/2; hu,hv=(kind[2]-kind[0])/2,(kind[3]-kind[1])/2; V=[o+X*a*w/2+Y*b*h/2-fc*w*bend for a,b in Q4]; U=[[un+a*hu,vn-b*hv] for a,b in Q4]; ao=np.asarray(ao,float)*np.ones(4); wi=np.asarray(wind,float)*np.ones(4); N=n if np.ndim(n)==2 else np.tile(n,(4,1))
  if flat: m.add(V,N,U,np.c_[ao,wi,np.full(4,rnd),np.ones(4)],[[0,1,2],[0,2,3]]); return
  m.add(V+[o+fc*w*.04],np.r_[N,[nz(N.mean(0)+fc*.4)]],U+[[un,vn]],np.c_[np.r_[ao,ao.mean()*.92],np.r_[wi,wi.mean()],np.full(5,rnd),np.ones(5)],[[0,1,4],[1,2,4],[2,3,4],[3,0,4]])
def mound(T,far=False):
  """一丛灌木：E=[(x,y,z,rx,ry,rz)…] 几个扁圆并成的大形，里头实心芯子，外面插叶簇。n 几簇，card 多大，kinds 用哪几格"""
  r=np.random.default_rng(T['seed']); m=M(); E=np.array(T['E'],float); top=(E[:,1]+E[:,4]).max(); c=np.array([E[:,0].mean(),.12,E[:,2].mean()]); k=T.get('k',.16)
  def march(d,off):   # 从里往外找最外头那层皮：几个扁圆离得开、一高一低也不会跑飞
    t=np.linspace(.02,1.5,150); D=np.stack([sdf(E,c+d*q,k) for q in t],1)-off; h=np.where(D<0,np.arange(150)[None],-1).max(1); h=np.clip(h,0,148); a,b=D[np.arange(len(d)),h],D[np.arange(len(d)),h+1]; f=np.clip(-a/np.maximum(b-a,1e-6),0,1); return c+d*(t[h]+f*(t[1]-t[0]))[:,None]
  shade=lambda p,n:np.clip((.30+.70*np.clip(p[:,1]/top,0,1)**.8)*(.72+.28*np.clip(n[:,1]+.5,0,1)),.34,1)
  d=FIB(16 if far else 34); d=d[d[:,1]>-.35]; x=march(d,-T['card']*.16); x[:,1]=np.maximum(x[:,1],-.05); f=ConvexHull(d).simplices; v=x[f]; fn=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); b=(fn*(v.mean(1)-c)).sum(1)<0; f[b]=f[b][:,[0,2,1]]; f=f[d[f][:,:,1].min(1)>-.9]; ck=T['carp']; gn=grad(E,x); ao=shade(x,gn)*.62; ff=f.reshape(-1); tri=np.array([[0,0],[1,0],[.5,1.]]); s=.62; ox,oy=r.uniform(0,1-s,len(f)),r.uniform(0,1-s,len(f)); uv=np.stack([ck[0]+(ck[2]-ck[0])*(ox[:,None]+tri[None,:,0]*s),ck[1]+(ck[3]-ck[1])*(oy[:,None]+tri[None,:,1]*s)],-1).reshape(-1,2)
  m.add(x[ff],gn[ff],uv,np.c_[ao[ff],np.full(len(ff),.12),np.full(len(ff),.4),np.ones(len(ff))],np.arange(len(ff)).reshape(-1,3))
  n=T['n']; n=max(9,int(n*.30)) if far else n; d=FIB(int(n*1.42)); d=nz(d+r.normal(0,.07,d.shape)); d=d[d[:,1]>-.12][:n]; x=march(d,-T['card']*.08); gn=grad(E,x)
  if T.get('poke'): rp=np.random.default_rng(T['seed']+5); x=x+nz(d+[0,.35,0])*(rp.random(len(x))**2.5*T['poke'])[:,None]   # 几簇伸出去一截：外形不是一个圆球
  for p,nn in zip(x,gn):
    kd=T['kinds'][int(r.random()*len(T['kinds']))]; up=T.get('up',.8); sz=T['card']*r.uniform(.82,1.2)*(1.75 if far else 1.); fc=nz(nn*[1,T.get('ny',1.),1]+r.normal(0,.28,3)+[0,.18*T.get('ny',1.),0])
    if kd is TD.SPRAY: tg=nz(np.cross(nn,r.normal(size=3))); fc=nz(np.cross(tg,nn)+nn*.6+[0,.3,0]); Y=nz(nn*.9+[0,.45,0]+tg*r.uniform(-.5,.5)); o=p+Y*sz*.16
    else: Y=nz(np.array([0,up,0])+nn*[1,0,1]*.6+r.normal(0,.35,3)); o=p+nn*.01
    Y=nz(Y-fc*(Y@fc)); X=np.cross(Y,fc); V=np.array([o+X*a*sz/2+Y*b*sz/2 for a,b in Q4]); N=nz(grad(E,V)*.8+nn*.5+[0,.25,0]); quad(m,o,X,Y,sz*r.choice([-1,1]),sz,kd,N,shade(V,N),np.clip(V[:,1]*.5,.05,.6),r.random(),.13,far)
  if T.get('bloom') and not far:
    d=FIB(T['bloom']*2); d=d[d[:,1]>.12][:T['bloom']]; d=nz(d+r.normal(0,.12,d.shape)); x=march(d,T['card']*.10); gn=grad(E,x)
    for p,nn in zip(x,gn): fc=nz(nn+r.normal(0,.22,3)+[0,.35,0]); X=nz(np.cross(fc,r.normal(size=3))); quad(m,p,X,np.cross(fc,X),*[r.uniform(.13,.18)]*2,BLOOM,fc,1.,.35,r.random(),.05,True)
  return m.out()
def twiggy(T,far=False):
  """散的一丛：一把细枝从根上往外弯，枝上一路插叶梢"""
  r=np.random.default_rng(T['seed']); m=M(); K=T['k'] if not far else max(4,T['k']//2); H=T['H']
  for k in range(K):
    a=k*2.4+r.normal(0,.2); d=np.array([np.cos(a),0,np.sin(a)]); L=T['R']*r.uniform(.65,1.1); h=H*r.uniform(.70,1.06)*(1.12 if k%3==0 else .92); P=lambda t:d*(.05+L*t**1.35)+[0,h*(1.35*t-.35*t*t)-.06,0]
    if not far: tube(m,[P(0),P(.4),P(.85)],[.020,.014,.006],4,1,[.35,.55,.7],wind=np.array([0,.12,.35]))
    for q in range(3 if far else T['per']):
      t=(.42+.58*(q+.5)/(3 if far else T['per'])); p=P(t); ax=nz(P(min(1,t+.05))-P(t-.05)); sd=nz(np.cross(ax,[0,1,0]))*(1 if q%2 else -1); Y=nz(ax*.75+sd*(.75 if q<T['per']-1 else .1)+[0,.28,0]+r.normal(0,.12,3)); fc=nz(np.array([0,.8,0])+d*.55+r.normal(0,.2,3)); fc=nz(fc-Y*(fc@Y)); X=np.cross(Y,fc); sz=T['card']*r.uniform(.85,1.15)*(1.7 if far else 1.); o=p+Y*sz*.42; N=nz(d*.45+[0,.8,0]+fc*.3); g=.42+.55*t; quad(m,o,X,Y,sz,sz,TD.SPRAY,N,[g*.7,g*.7,g,g],[.2*t,.2*t,.5*t,.5*t],r.random(),.14,far)
  return m.out()
def fern(T,far=False):
  """蕨：叶子一圈，先往上再往外拱，叶尖垂；横着是个浅 V，里外两圈高低不同"""
  r=np.random.default_rng(T['seed']); m=M(); n=6 if far else T['n']; u0,v0,u1,v1=FROND; um=(u0+u1)/2; S=[0,.5,1] if far else [0,.28,.56,.80,1]
  for k in range(n):
    inner=(not far) and k>=n-3; a=k*2*np.pi/(n if far else n-3)+r.uniform(-.2,.2)+(.5 if inner else 0); d=np.array([np.cos(a),0,np.sin(a)]); s=np.array([-d[2],0,d[0]]); L=T['L']*r.uniform(.82,1.15)*(.80 if inner else 1.); w=L*(.40 if far else .29); hi=(1.15 if inner else .80)*r.uniform(.88,1.12); out=.52 if inner else .86; P=[];U=[];C=[];N=[]; g=r.random(); tw=r.normal(0,.16)
    ax=lambda t:d*L*(out*t+.05)+[0,L*hi*(1.18*t-.98*t**2.1)-.03,0]; s2=nz(s+np.array([0,tw,0]))
    for t in S:
      c=ax(t); tg=nz(ax(min(1,t+.04))-ax(max(0,t-.04))); nn=nz(np.cross(s2,tg)); nn=nn if nn[1]>0 else -nn
      for q in(-1,0,1): P.append(c+s2*q*w*.5+nn*abs(q)*w*.13); U.append((um+q*(u1-u0)*.5,v1+(v0-v1)*t)); N.append(nz(nn*.6+[0,.55,0]+s2*q*.25+d*.2)); C.append([np.clip(.26+.74*t**.7,0,1),.12+.55*t*t,g,1])
    I=[]
    for j in range(len(S)-1):
      for q in(0,1): i=j*3+q; I+=[[i,i+1,i+4],[i,i+4,i+3]]
    m.add(P,N,U,C,I)
  return m.out()
def piece(r):
  """藤条贴图上随便截一段（五六片叶子）：散叶用它，叶子大小和藤上的一样，不像贴了一颗小卷心菜"""
  u0,v0,u1,v1=STRAND; h=(v1-v0)*.24; a=v0+(v1-v0)*r.uniform(.02,.74); return(u0,a,u1,a+h)
def vine(T,far=False):
  """垂藤：W 宽，strands=[(x,长,离墙)…]；顶上盖一排爬藤片，下面一条条长短不齐"""
  r=np.random.default_rng(T['seed']); m=M(); u0,v0,u1,v1=STRAND
  cap=T.get('cap',()); cap=cap[::2] if far and len(cap)>9 else cap; k=1.35 if far and len(T.get('cap',()))>9 else 1.; lo=min([c[1] for c in cap],default=-1)
  for ly in((1,) if far else (0,1)):   # 两层：底层暗、贴墙、大一圈，当影子和厚度；上层亮、离墙远近不一
    for x,y,s in cap[::1 if ly else 2]:
      fc=nz(np.array([r.normal(0,.30),(.34 if y>-.35 else .10)+r.normal(0,.12),1.])); Y=nz(np.array([r.normal(0,.22),1.,0])-fc*fc[1]); s=s*k*(1.12 if ly else 1.35); hi=1-.45*y/min(lo,-.4)*(-1 if y>0 else 1); g=(np.array([.42,.42,.88,.88]) if ly else np.full(4,.16))*(max(.5,hi) if ly else 1.)*r.uniform(.80,1.12); quad(m,np.array([x+(0 if ly else .04),y-(0 if ly else .07),((r.uniform(.08,.16) if T.get('thin') else r.uniform(.13,.27)) if ly else .045)]),np.cross(Y,fc),Y,s*r.choice([-1,1]),s,IVY,nz(fc+[0,.35,0]),g,[.18,.18,.05,.05],r.random(),.12,far)
  S=T['strands']; S=S[::2] if far and len(S)>4 else S
  for x,L,z in S:
    w=T.get('w',.36)*r.uniform(.85,1.15)*(1.8 if far else 1.); n=2 if far else 3; ph=r.uniform(0,6.28); P=[];U=[];C=[];N=[]; g=r.random(); yaw=r.normal(0,.35); X=np.array([np.cos(yaw),0,-np.sin(yaw)]); F=np.array([np.sin(yaw),0,np.cos(yaw)]); vv=min(1.,L/(w*5.6)) 
    for j in range(n+1):
      t=j/n; c=np.array([x+.07*np.sin(ph+t*3.2)*L*.5,.04-L*t,z*(1-.35*t)+.05])
      for q in(-1,1): P.append(c+X*q*w/2); U.append((u0 if q<0 else u1,v1-(v1-v0)*(vv*(1-t)))); N.append(nz(F+[0,.35,0]+X*q*.4)); C.append([.60+.32*min(1,t*1.6),.06+.75*t,g,1])
    I=[]
    for j in range(n): i=2*j; I+=[[i,i+2,i+1],[i+1,i+2,i+3]]
    m.add(P,N,U,C,I)
    if not far:   # 同一条藤再转个方向叠一张，贴图错开半截：前一张漏空的地方正好有叶子，藤梢不会断成一粒粒
      a2=yaw+1.15; X2=np.array([np.cos(a2),0,-np.sin(a2)]); P2=np.array(P); k2=np.arange(len(P2))//2; mid=(P2[0::2]+P2[1::2])/2; sg=np.where(np.arange(len(P2))%2,1,-1)[:,None]; U2=np.array(U); U2[:,0]=u0+u1-U2[:,0]; U2[:,1]=np.where(vv<.80,U2[:,1]-(v1-v0)*.17,v1-(v1-U2[:,1])*.82); C2=np.array(C); C2[:,0]*=.82; m.add(mid[k2]+X2*sg*w*.40+np.array([0,-.05*L,.0]),N,np.clip(U2,[u0,v0],[u1,v1]),C2,I)
    if not far:   # 藤条两边再伸出大小不一的叶簇，越往下越小、越稀：不是一串一样的珠子
      rv=np.random.default_rng(int(1000*(x+2)*L)+T['seed']); q=rv.uniform(.04,.10)
      while q<.90:
        c=np.array([x+.07*np.sin(ph+q*3.2)*L*.5,.04-L*q,z*(1-.35*q)+.09]); sd=rv.choice([-1,1]); s=w*rv.uniform(.34,.80)*(1.12-.55*q); fc=nz(np.array([sd*.45+rv.normal(0,.2),.25,1.])); Y=nz(np.array([-sd*rv.uniform(.1,.7),1.,0])-fc*fc[1]); quad(m,c+np.array([sd*w*rv.uniform(.10,.30),0,rv.uniform(.0,.05)]),np.cross(Y,fc),Y,s*1.05*rv.choice([-1,1]),s*1.35,piece(rv),nz(fc+[0,.35,0]),rv.uniform(.52,.92)*np.array([.75,.75,1.,1.]),.10+.7*q,rv.random(),.12,True); q+=rv.uniform(.05,.15)/max(L,.8)*1.6
  if not far and cap and not T.get('thin'):   # 上面那团：边上再散出一圈小叶簇，前面几簇亮的
    rv=np.random.default_rng(T['seed']+9)
    for q in range(16):
      x,y,s=cap[q%len(cap)]; a=rv.uniform(0,6.283); fr=q%4==0; p=np.array([x+np.cos(a)*s*(.62 if not fr else .2),y+np.sin(a)*s*(.55 if not fr else .2),rv.uniform(.18,.34) if not fr else rv.uniform(.34,.46)]); ss_=rv.uniform(.24,.46); fc=nz(np.array([np.cos(a)*.6,.30+.3*np.sin(a),1.])); Y=nz(np.array([rv.normal(0,.5),1.,0])-fc*fc[1]); quad(m,p,np.cross(Y,fc),Y,ss_*rv.choice([-1,1]),ss_*1.5,piece(rv),nz(fc+[0,.4,0]),rv.uniform(.55,.8) if not fr else .9,.2,rv.random(),.14,True)
  return m.out()
D_,L_,S_=TD.DENSE,TD.LOOSE,TD.SPRAY
LEAFY={
 'shrA':(mound,dict(seed=3,carp=TD.CARP,kinds=[S_,L_,S_,D_],card=.56,n=86,poke=.34,k=.09,E=[(-.16,.60,-.04,.46,.62,.44),(.46,.30,.16,.62,.30,.44),(-.66,.26,-.10,.40,.34,.42),(.10,.20,.50,.56,.24,.36),(.30,.52,-.30,.32,.46,.32)])),
 'shrA_b':(mound,dict(seed=17,carp=TD.CARP,kinds=[S_,L_,S_,D_],card=.56,n=80,poke=.36,k=.09,E=[(.38,.66,-.06,.40,.60,.42),(-.20,.40,.06,.62,.40,.48),(-.74,.20,.10,.42,.26,.38),(.10,.18,.46,.56,.22,.36)])),
 'shrD':(mound,dict(seed=9,carp=TD.CARP,kinds=[S_,L_,S_],card=.40,n=96,k=.09,poke=.24,E=[(0,.36,0,.58,.50,.52),(.44,.26,.20,.40,.36,.38),(-.42,.28,-.14,.42,.38,.40),(-.06,.22,.44,.38,.30,.34)])),
 'shrD_b':(mound,dict(seed=26,carp=TD.CARP,kinds=[S_,L_,S_],card=.41,n=92,k=.09,poke=.26,E=[(.10,.40,-.05,.52,.54,.50),(-.40,.26,.16,.46,.36,.40),(.48,.24,-.10,.38,.34,.36),(.06,.20,.46,.40,.28,.32)])),
 'shrC':(twiggy,dict(seed=8,k=12,H=1.25,R=.95,per=4,card=.50))}
LOW={
 'shrB':(mound,dict(seed=5,carp=CARP,ny=.62,kinds=[ROUND],card=.50,n=60,k=.07,poke=.26,E=[(-.26,.42,-.06,.40,.46,.40),(.34,.22,.06,.52,.26,.40),(-.04,.16,.42,.50,.22,.32),(.74,.14,-.12,.28,.20,.28)])),
 'shrB_b':(mound,dict(seed=15,carp=CARP,ny=.62,kinds=[ROUND],card=.50,n=56,k=.07,poke=.30,E=[(.30,.34,.0,.34,.42,.36),(-.22,.20,.10,.56,.24,.42),(-.66,.26,-.08,.28,.34,.28),(.12,.14,-.40,.46,.18,.30)])),
 'fernA':(fern,dict(seed=4,n=12,L=.86)),'fernA_b':(fern,dict(seed=11,n=11,L=.95)),
 'vineA':(vine,dict(seed=6,w=.34,cap=[(-.62,-.08,.78),(-.05,-.02,.86),(.55,-.10,.80),(-.32,-.52,.70),(.30,-.60,.66),(.72,-.55,.50)],strands=[(-.86,1.15,.10),(-.60,1.95,.14),(-.34,1.35,.18),(-.10,2.25,.12),(.14,1.55,.18),(.38,1.05,.12),(.58,2.0,.16),(.82,1.40,.10)])),
 'vineB':(vine,dict(seed=12,w=.34,thin=1,cap=[(-.92,-.04,.46),(-.58,-.10,.58),(-.18,-.03,.62),(.22,-.09,.60),(.60,-.03,.54),(.94,-.08,.42),(-.74,-.42,.46),(-.30,-.40,.54),(.36,-.44,.48),(.74,-.36,.38),(-.40,-.74,.42),(.30,-.78,.36),(-.46,-1.04,.32)],strands=[(-.96,.75,.06),(-.78,1.35,.08),(-.52,1.85,.09),(-.30,1.25,.10),(-.04,.95,.08),(.12,1.55,.07),(.32,2.15,.09),(.54,1.05,.08),(.76,1.45,.06),(.95,.65,.05)])),
 'vineC':(vine,dict(seed=20,w=.32,strands=[(-.26,1.7,.06),(.0,2.9,.0),(.20,2.2,.08)]))}
LOW['shrBf']=(mound,dict(LOW['shrB'][1],seed=23,bloom=22,E=[(.18,.38,.04,.44,.42,.42),(-.36,.26,-.14,.42,.30,.38),(-.10,.18,.40,.46,.22,.32),(.60,.18,.18,.32,.24,.30)]))
def tuck(m,gap=.15):
  """悬空的叶团往里靠：离别的叶子超过 gap 米的，往里塞进去 8 厘米（第四轮 shrA_b 顶上有一团离下面 29 厘米，像浮在半空）"""
  p=np.asarray(m['p']).copy(); par=list(range(len(p)))
  def fd(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
  for a,b,c in np.asarray(m['i']).reshape(-1,3): par[fd(a)]=fd(b); par[fd(b)]=fd(c)
  g=np.array([fd(i) for i in range(len(p))]); C=[c for c in(np.where(g==q)[0] for q in np.unique(g)) if len(c)>=4]; S=lambda c: np.concatenate([p[c].mean(0)+(p[c]-p[c].mean(0))*s for s in(0,.35,.7)]); n=0
  for _ in range(3):
    for c in C:
      if p[c][:,1].mean()<.35: continue
      a=S(c); o=np.concatenate([S(d) for d in C if d is not c]); D=a[:,None]-o[None]; d=np.sqrt((D**2).sum(-1)); i,j=np.unravel_index(d.argmin(),d.shape)
      if d[i,j]>gap: p[c]-=(D[i,j]*(1+.08/d[i,j])).astype(p.dtype); n+=1
  return dict(m,p=p),n
def build(J):
  R={}
  for k,(f,T) in J.items():
    R[k]=f(T); R[k+'F']=f(T,True)
    if f is mound:
      for q in(k,k+'F'): R[q],n=tuck(R[q],.15 if q==k else .20); print(q,'往里靠',n) if n else 0
    print(k,len(R[k]['i']),'面 远',len(R[k+'F']['i']),'大小',np.round(R[k]['p'].min(0),1),np.round(R[k]['p'].max(0),1))
  return R
if __name__=='__main__':
  for n,J in(('shrub',LEAFY),('low',LOW)): R=build(J); f=os.path.join(os.path.dirname(os.path.abspath(__file__)),f'../../../site/models/hero_v1/{n}.wasm'); heropack.write(f,R); print(heropack.check(R) or '检查通过',os.path.getsize(f)//1024,'KB')
