#!/usr/bin/env python3
"""通用精修的针叶树。两种长法：
云杉（firA firA_b firC firD）：树干上一层层「枝裙」，每层长短、朝向、缺口都不同；一根大枝 = 一张拱起来的弯片，先往外、再往下垂、枝尖翘起。
  裙子里头有一圈暗的实心芯子，层和层之间留暗缝，看得见一点树干。
松树（pinA）：光干子歪着长，顶上几团云一样的松针，用 trees_def 的叶团做法，换松针贴图。
顶点色同 trees_def：R 天光遮蔽，G 随风摆，B 随机 / 青苔，A 255=叶 0=木。贴图 hero_pine.webp，排版见 pine_bl.py。
用法：python3 pines_def.py → site/models/hero_v1/pines.wasm"""
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import heropack, trees_def as TD
from trees_def import M,tube,nz,bez,cell
TUFT,WIDE,LONG,CARP,DROOP=cell(0,0,512,512),cell(512,0,512,512),cell(0,512,512,512),cell(768,512,256,256),cell(768,768,256,256)
def bough(m,o,az,L,W,rise,drop,flip,cellr,ao0,ao1,rnd,tree_n,far=False,roll=0.,wind=.4):
  """一根大枝。o 枝根，az 方位，L 长，W 宽；rise 刚出树干时往上抬多少，drop 往下垂多少，flip 枝尖翘多少。横着是拱的，像瓦"""
  d=np.array([np.cos(az),0,np.sin(az)]); s=np.array([-d[2],0,d[0]]); up=np.array([0,1.,0]); s=s*np.cos(roll)+up*np.sin(roll)
  T=[0,1.] if far else [0,.34,.70,1.]; ax=lambda t:o+d*L*(t-.10*t*t)+up*L*(rise*t-drop*t**1.7+flip*max(0,t-.62)**1.5*2.2)
  P=[];U=[];C=[];N=[]; u0,v0,u1,v1=cellr; um=(u0+u1)/2
  for t in T:
    c=ax(t); tg=nz(ax(min(1,t+.05))-ax(max(0,t-.05))); n=nz(np.cross(s,tg)); n=n if n[1]>0 else -n; 
    for q in(-1,0,1):
      P.append(c+s*q*W*.5*(1-.12*(t<.2))-up*abs(q)*W*(.20+.06*t)); U.append((um+q*(u1-u0)*.5,v1+(v0-v1)*t)); N.append(nz(d*.62+n*.62+s*q*.42+tree_n*.25)); C.append([np.clip(ao0+(ao1-ao0)*t**.8-(.05 if q else 0),.05,1),wind*t,rnd,1])
  I=[]
  for j in range(len(T)-1):
    for q in(0,1): i=j*3+q; I+=[[i,i+1,i+4],[i,i+4,i+3]]
  m.add(P,N,U,C,I)
def fir(T,far=False):
  """T：seed, H 高, r 干粗, y0 最低一层多高, R 最宽处半径, skirts=[(高 0..1, 半径倍数, 几根, 往下垂)…] 从下往上, gap=[(层,方位,宽)] 缺枝"""
  r=np.random.default_rng(T['seed']); m=M(); H=T['H']; lean=np.array([T['lean'][0],0,T['lean'][1]]); K=T.get('roots',6); ph=r.uniform(0,6.28); n=4 if far else 12
  P=bez(np.array([0,-.45,0]),np.array([-.4*lean[0],H*.5,-.4*lean[2]]),np.array([0,H*.97,0])+lean,n); y=P[:,1]; R=T['r']*np.interp(y,[-.45,0,.35,1.,2.6,H],[1.9,1.45,1.15,.95,.80,.08]); at=lambda h:np.array([np.interp(h,y,P[:,c]) for c in range(3)])
  def shape(a,k):
    f=np.interp(y[k],[-.45,.15,.7,1.8],[1,.8,.30,.05]); g=max(np.exp(-(((a-ph-6.2832*j/K+np.pi)%(2*np.pi)-np.pi)/.30)**2) for j in range(K)); return 1+f*(.85*g-.2)+.03*np.sin(3*a+k*.7)
  tube(m,P,R,6 if far else 14,2,np.interp(y,[-.45,0,.5,T['y0'],T['y0']+1.2,H],[.30,.45,.80,.62,.30,.30]),shape=shape,moss=lambda V,N_:np.clip(1.2-V[...,1]*.8,0,1)*np.clip(N_[...,1]*1.6+.40,0,1))
  if not far:   # 最低一层下面留几根枯枝桩
    for k in range(T.get('stubs',5)):
      a=k*2.4+r.uniform(-.3,.3); h=T['y0']*r.uniform(.50,.98); o=at(h); d=np.array([np.cos(a),r.uniform(-.25,.15),np.sin(a)]); l=r.uniform(.35,.85); tube(m,[o,o+d*l*.55+[0,.02,0],o+d*l+[0,-.06*l,0]],[.045,.030,.008],5,1,[.6,.66,.6])
  S=T['skirts']; ns=len(S)
  for j,(t,rm,cnt,dr) in enumerate(S):
    h=T['y0']+(H-T['y0'])*t; o=at(h); L0=T['R']*rm*(1.07 if j%2 else .93)*(1.10 if far else 1.); cnt=max(4,round(cnt*.62)) if far else cnt; a0=j*1.9+r.random(); hi=t
    th=(S[j+1][0]-t if j+1<ns else 1-t)*(H-T['y0'])
    # 芯子：一圈暗针叶，挡住对面的天；比枝短一半
    nn=6 if far else 9; rr=L0*((.56 if far else .60)-.18*max(0,t-.5)); yb=h-L0*dr*.52; V=[];N=[];U=[];C=[]; aa=np.linspace(0,2*np.pi,nn+1)
    RG=((rr*.16,h+th*1.05,.16),(rr,yb,.30),(rr*.12,yb+.16*L0,.08)) if far else ((rr*.16,h+th*1.05,.14),(rr*.52,(h+th*1.05+yb)/2,.18),(rr,yb,.30),(rr*.12,yb+.16*L0,.08))
    for q,(ra,yy,ao) in enumerate(RG):
      for k,a in enumerate(aa): w=1+.12*np.sin(k%nn*2.7+j); V.append(o*[1,0,1]+[np.cos(a)*ra*w,yy+(.10*L0*np.sin(k%nn*1.9+j) if q==len(RG)-2 else 0),np.sin(a)*ra*w]); N.append(nz(np.array([np.cos(a),.55 if q<len(RG)-1 else -.8,np.sin(a)]))); C.append([ao+.10*hi,.1,.3,1])
    V=np.array(V); N=np.array(N); C=np.array(C); rc=np.random.default_rng(T['seed']*7+j); cw,ch=CARP[2]-CARP[0],CARP[3]-CARP[1]   # 每一面各取一块满铺针叶，不拉长
    for q in range(len(RG)-1):
      for k in range(nn):
        a=q*(nn+1)+k; F=[a,a+1,a+nn+2,a+nn+1]; z=rc.uniform(.62,.80); ox,oy=CARP[0]+cw*rc.uniform(0,1-z),CARP[1]+ch*rc.uniform(0,1-z); m.add(V[F],N[F],[(ox+cw*z*x,oy+ch*z*y) for x,y in((.25,1),(.75,1),(1,0),(0,0))][::1],C[F],[[0,1,2],[0,2,3]])
    # 枝：两圈错开。上圈短、贴着树干往上抬；下圈长、垂
    for ring in((1,) if far else (0,1,2)):   # 0 里圈短，1 外圈长垂，2 压在外圈缝上的一圈
      c2=cnt if far else round(cnt*1.30) if ring else max(4,round(cnt*.95))
      for k in range(c2):
        a=a0+(k+(.25,0,.5)[ring])*2*np.pi/c2+r.normal(0,.11); g=1.
        for gj,ga,gw in T.get('gap',()):
          if gj==j and abs((a-ga+np.pi)%(2*np.pi)-np.pi)<gw: g=.55
        side=1+T.get('lop',.0)*np.cos(a-T.get('lopa',0)); L=L0*r.uniform(.82,1.12)*(.66,1.06,.92)[ring]*g*side; W=max(L*(.86 if far else r.uniform(.60,.76)),.42*L0); W=min(W,2.35); lift=(th*.34,0,th*.16)[ring]; yy=r.uniform(-.16,.16)*th
        cr=WIDE if (r.random()<.55 or L<1.) else LONG; bough(m,at(h+lift+yy),a,L,W*(1.12 if cr is LONG else 1.),T.get('rise',.10)+.26*hi,dr*1.16*(1-.30*hi)*r.uniform(.85,1.15),T.get('flip',.62),cr,.10+.16*hi,.90+.12*hi if ring else .74+.2*hi,r.random(),nz(np.array([np.cos(a),.4,np.sin(a)])),far,r.normal(0,.10),.18+.30*hi)
  # 树梢：一根细主梢，往下两三圈短枝，不是光滑的尖锥
  tube(m,[at(H*.80),at(H*.93),at(H*.97)+[0,H*.040,0]],[.004*H,.0022*H,.0006*H],4 if far else 5,1,[.4,.6,.8])
  for q,(hh,l,c) in enumerate(((.980,.024,3),(.940,.050,5),(.890,.082,6)) if not far else ((.975,.036,4),(.92,.066,5))):
    for k in range(c):
      a=k*2*np.pi/c+q*.9+r.normal(0,.15); d=np.array([np.cos(a),0,np.sin(a)]); s_=np.array([-d[2],0,d[0]]); l_=H*l*r.uniform(.85,1.15)*T.get('tip',1.); o=at(H*hh); e=d*l_*.86+[0,l_*.42,0]; w=l_*(.32 if far else .40); u0,v0,u1,v1=LONG; g=.72+.08*(2-q)
      m.add([o-s_*w-[0,.05*l_,0],o,o+s_*w-[0,.05*l_,0],o+e-s_*w-[0,.18*l_,0],o+e,o+e+s_*w-[0,.18*l_,0]],np.tile(nz(d+[0,.6,0]),(6,1)),[(u0,v1),((u0+u1)/2,v1),(u1,v1),(u0,v0),((u0+u1)/2,v0),(u1,v0)],[[g*.8,.4,.5,1]]*3+[[1.,.5,r.random(),1]]*3,[[0,1,4],[0,4,3],[1,2,5],[1,5,4]])
  u0,v0,u1,v1=LONG; o=at(H*.965); l_=H*.066; w=l_*.13
  for k in(0,1): s_=np.array([[1.,0,0],[0,0,1.]][k]); m.add([o-s_*w,o+s_*w,o+s_*w+[0,l_,0],o-s_*w+[0,l_,0]],[[0,1,0]]*4,[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],[[.9,.4,.5,1]]*4,[[0,1,2],[0,2,3]])
  return m.out()
# 云杉 A「塔」：高 10，五大层加上头几小层，层距下疏上密，左右不对称
FA=dict(seed=5,H=10.0,r=.30,y0=1.45,R=4.30,lean=(.12,-.08),lop=.10,lopa=.8,skirts=[(0,.96,9,.56),(.12,1.,10,.54),(.25,.84,9,.56),(.37,.76,8,.54),(.49,.58,8,.54),(.60,.52,7,.52),(.71,.40,7,.50),(.80,.31,6,.46),(.89,.20,5,.42)],gap=[(1,2.2,.45),(3,5.0,.5)])
# 云杉 B「瘦高」：窄，枝短而密，一边缺枝，顶稍歪
FB=dict(seed=18,H=11.8,r=.31,y0=1.9,R=4.10,lean=(-.35,.2),lop=.22,lopa=3.6,rise=.10,skirts=[(0,.86,9,.66),(.10,1.,9,.62),(.21,.84,9,.64),(.32,.80,8,.62),(.42,.62,8,.62),(.52,.58,7,.60),(.62,.46,6,.58),(.70,.42,6,.56),(.79,.30,6,.52),(.87,.21,5,.45)],gap=[(0,.6,.6),(2,1.4,.5),(5,.3,.5)])
# 云杉 D「小杉」：四米多，枝贴地，圆胖，摆路边
FD=dict(seed=33,H=4.6,r=.12,y0=.42,R=1.62,lean=(.06,.05),stubs=0,roots=4,rise=.22,flip=.5,skirts=[(0,1.,9,.46),(.17,.92,8,.48),(.34,.76,8,.48),(.50,.60,7,.46),(.65,.44,6,.42),(.79,.28,5,.36)],gap=[(1,4.,.4)])
# 松 A「迎客」：干子歪着长，几团扁扁的松针云，一低两高，偏一边
PA=dict(seed=41,fper=12,sprig=False,fill=False,droop=0.,aomin=.50,rough=.15,h=7.2,lean=(1.15,.35),r=.34,roots=6,flare=.9,card=.98,per=48,taper=(.40,.12),fork=3.2,gap=1.1,rise=.30,pads=[
 (15,2.75,4.85,1.65,.92,[(.6,.4,-.05,.6),(-.1,-.8,.1,.6),(.3,-.2,.5,.45)]),(170,2.35,5.95,1.65,.95,[(.6,-.4,0,.6),(.0,.8,.1,.55),(-.2,0,.5,.45)]),(275,2.00,7.05,1.50,.92,[(.5,.5,0,.6),(-.1,-.75,.1,.55)]),(85,1.75,7.75,1.45,.90,[(.5,-.5,0,.6),(.1,.7,.05,.5)]),(0,.30,9.15,1.60,1.0,[(.55,.5,-.2,.6),(-.6,.2,-.15,.62),(.1,-.7,-.1,.5)]),(215,1.60,8.30,1.15,.80,[(.4,.5,0,.55)]),(330,2.10,6.20,1.20,.80,[(.3,-.6,0,.55)]),(20,.55,6.85,1.30,1.05,[(.4,.5,.1,.6),(-.5,-.3,.1,.6)]),(200,.45,7.75,1.15,.95,[(.4,-.5,.1,.6)])])
def pine(T,far=False):
  """松：借 trees_def 的叶团，叶簇全换松针团"""
  keep={k:getattr(TD,k) for k in('DENSE','LOOSE','SPRAY','DROOP','CARP')}
  for k in('DENSE','LOOSE','SPRAY'): setattr(TD,k,TUFT)   # 同一个对象：trees_def 就全按「从团里往外戳的枝梢」来插
  TD.DROOP=tuple(list(TUFT))
  try: return TD.whole(TD.tree(T,far),T,.62 if far else .38)
  finally:
    for k,v in keep.items(): setattr(TD,k,v)
JOB={'firA':(fir,FA),'firA_b':(fir,FB),'firD':(fir,FD),'pinA':(pine,PA)}
def build():
  R={}
  for k,(f,T) in JOB.items():
    R[k]=f(T); R[k+'F']=f(T,True); print(k,len(R[k]['i']),'面 远',len(R[k+'F']['i']),'大小',np.round(R[k]['p'].min(0),1),np.round(R[k]['p'].max(0),1))
  return R
if __name__=='__main__':
  R=build(); f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../site/models/hero_v1/pines.wasm'); heropack.write(f,R); print(heropack.check(R) or '检查通过',os.path.getsize(f)//1024,'KB')
