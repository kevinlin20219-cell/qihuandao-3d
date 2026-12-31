#!/usr/bin/env python3
"""第十次的石头清单：每块用几个大块、怎么切、哪里长苔。形状占地照旧，石头位置、大小不用改。
  python3 hew_def.py build            全部重做，写到 hero_hew.wasm（和这个文件放一起，游戏不下载它）。约 2 分钟
  python3 hew_def.py moss             只重做苔藓，石头一个面都不动。平时改苔用这个：build 每次切出来的裂口位置都会变，打过分的石头就没了
  python3 hew_def.py put 包 包 …      把包里同名的石头换成新的；别的模型一个字节不变。各章重跑完自己的 hero1–hero5.py 以后跑这一句
  新石头不进 hero.wasm：第六章直接读那个包、第七章从那里取，它们打光要用旧贴图里的朝向，新石头没有贴图，换进去光会错。"""
import numpy as np, rock_hew as H
from sculpt import Rock
D=np.radians
def _b(r,c,h,cuts=(),n=3,**k):
  q=np.random.default_rng(int(abs(c[0]*911+c[1]*377+c[2]*131+h[0]*57)*100)); o=[(1,1),(1,-1),(-1,1),(-1,-1)]; C=list(cuts)
  for a in q.permutation(4)[:n]: x,z=o[a]; t=q.uniform(.52,.86); w=q.uniform(.35,.65); C.append(((x*h[0]*t,0,z*h[2]*t),(x*w,q.uniform(-.04,.26),z*(1-w)*1.1)))
  k.setdefault('facet',2); k.setdefault('tilt',.13); return r.block(c,h,cuts=C,wear=0.,split=1,**k)
def rockB():
  """竖裂：两大片竖石，左高右低，顶都是斜平面；脚边一小块"""
  r=Rock(101)
  _b(r,(-.52,.50,-.06),(.74,1.08,1.10),yaw=D(9),roll=D(4),lean=(D(6),D(7),D(4),D(7)),top=(.34,-.14),under=1.2,cuts=[((-.60,.70,.80),(-.62,.42,.62)),((.50,.92,.80),(.40,.66,.60))])
  _b(r,(.74,.18,.04),(.52,.86,.98),yaw=D(-7),roll=D(-4),lean=(D(8),D(6),D(8),D(3)),top=(.12,.15),under=.9,cuts=[((.42,.55,.70),(.66,.48,.56))])
  _b(r,(.46,-.04,1.02),(.44,.36,.36),yaw=D(28),roll=D(-5),pitch=D(3),lean=(D(10),.1,D(10),D(10)),under=.6)
  return r,dict(seed=101,bend=0,moss_kw=dict(cover=.74,thick=.050,tall=.024,bias=(-.3,-.25),spots=[(-.925,1.335,.01,.075,.42),(-.915,1.41,-.01,.11,.55),(-.90,1.47,.02,.16,.68),(-.88,1.58,-.03,.21,.75)]))
def rockC():
  """层叠：三块厚板错开摞着，每层露出一截平台。板是方的，角上只切一刀；切多了成一块圆饼"""
  r=Rock(112)
  _b(r,(.02,.04,.04),(1.26,.54,1.06),n=1,facet=1,yaw=D(9),roll=D(-3),lean=(D(8),D(12),D(7),D(10)),top=(.03,.09),under=.7,cuts=[((1.05,.1,.90),(.70,.12,.70))])
  _b(r,(-.24,.74,-.16),(.98,.34,.86),n=1,facet=1,yaw=D(-15),roll=D(6),lean=(D(7),D(12),D(9),D(6)),top=(.10,.05),under=.36,cuts=[((-.80,.05,.70),(-.62,.16,.72))])
  _b(r,(.22,1.18,-.28),(.62,.32,.56),n=1,facet=1,yaw=D(28),roll=D(-10),pitch=D(5),lean=(D(10),D(8),D(7),D(12)),top=(-.12,.10),under=.34,cuts=[((.48,.14,.44),(.62,.36,.62))])
  return r,dict(seed=112,bend=0,moss_kw=dict(cover=.50,bias=(-.45,-.25)))
def rockD():
  """斜劈：一大片厚石斜插进地里，旁边一片小的，脚下两块"""
  r=Rock(123)
  for x,hh,w,z,d,yw in((-.42,1.16,.66,-.12,1.08,6),(.52,.70,.38,.20,.92,-14),(.98,.30,.32,-.42,.55,24)):
    r.block((x,.18,z),(w,hh,d),yaw=D(yw),roll=D(-22 if x<0 else -30 if x<.8 else -12),lean=(D(6),D(7),D(4),D(5)),top=(.36,.08),facet=2,tilt=.13,wear=0.,under=1.1,split=1,cuts=[((0,hh*.72,d*.84),(.10,.50,.80)),((-w*.5,hh*.80,-d*.6),(-.5,.62,-.5))])
  _b(r,(-1.02,-.02,.62),(.46,.40,.42),yaw=D(22),roll=D(12),lean=(D(10),.1,D(10),D(10)),under=.6); _b(r,(.74,.16,-.80),(.56,.56,.42),yaw=D(14),roll=D(-16),lean=(D(10),.1,D(10),D(10)),top=(.12,-.08),under=.8)
  return r,dict(seed=123,steps=2,moss_kw=dict(cover=.64,bias=(.4,.2)))
def rockE():
  """平顶：又宽又矮的石台，后面坐着半高的一块，脚边靠一块"""
  r=Rock(134)
  _b(r,(-.05,.10,-.02),(1.50,.74,1.28),yaw=D(-6),roll=D(5),pitch=D(3),lean=(D(9),D(8),D(8),D(9)),top=(.12,.10),under=.8,cuts=[((1.05,.30,1.05),(.62,.34,.70)),((-1.30,.35,.80),(-.72,.40,.56))])
  _b(r,(-.52,.90,-.42),(.76,.38,.66),yaw=D(31),roll=D(-7),lean=(D(9),D(7),D(9),D(8)),top=(.20,.16),under=.5,cuts=[((.60,.20,.50),(.70,.30,.62)),((-.62,.24,.40),(-.60,.42,.62))])
  _b(r,(1.10,.20,1.02),(.56,.50,.46),yaw=D(-30),roll=D(16),pitch=D(12),lean=(D(9),.1,D(9),D(9)),under=.7,cuts=[((-.3,.28,.2),(-.5,.8,.5))])
  return r,dict(seed=134,moss_kw=dict(cover=.50,bias=(-.35,-.35)))
def rockF():
  """叠靠：一大块主石，顶是一整面斜坡；右边靠着矮一半的一块，前面一级台"""
  r=Rock(145)
  _b(r,(-.26,.46,-.18),(.98,1.10,.98),yaw=D(-10),roll=D(3),lean=(D(9),D(9),D(7),D(9)),top=(.26,-.10),under=1.2,cuts=[((.62,.80,.30),(.72,.62,.16)),((.62,.70,.80),(.40,.52,.74)),((-.88,.50,.74),(-.70,.40,.58))])
  _b(r,(.86,.10,.12),(.52,.74,.86),yaw=D(12),roll=D(7),lean=(D(9),D(8),D(9),D(6)),top=(.10,.14),under=.9,cuts=[((.40,.42,.60),(.66,.45,.58))])
  _b(r,(-.30,.02,.96),(.74,.42,.42),yaw=D(-14),lean=(D(10),0,D(9),D(9)),top=(.06,.10),under=.7)
  return r,dict(seed=145,moss_kw=dict(cover=.50,bias=(-.4,-.3)))
def rockG():
  """平顶矮石：岸边、路边单独摆的一块"""
  r=Rock(156)
  _b(r,(.0,.10,.0),(1.20,.80,1.00),yaw=D(12),roll=D(-4),pitch=D(3),lean=(D(10),D(9),D(9),D(11)),top=(-.10,.10),under=.8,cuts=[((-.85,.40,.75),(-.62,.52,.60)),((.95,.45,-.60),(.72,.45,-.50))])
  _b(r,(.86,-.02,.78),(.42,.36,.38),yaw=D(-25),roll=D(12),lean=(D(10),.1,D(10),D(10)),under=.6)
  return r,dict(seed=156,steps=5,moss_kw=dict(cover=.38,bias=(-.4,.2)))
def _p(seed,h,cuts,**k):
  from rocks_def import HULL
  r=Rock(seed); r.hull(HULL[h],split=1,facet=1,tilt=.12,wear=0.,low=-.45,cuts=cuts); return r,dict(seed=seed,bev=.014,chips=5,steps=1,chip=(.03,.08),floor=-.45,step=.5,ch=dict(big=.10,k=(1,2)),moss_kw=dict(cover=.30,thick=.040,vox=.014,faces=1100,tufts=320,foot=.5,ymin=.25,scale=.6,**k))
def pebA(): return _p(201,'pA',[((.38,.55,.35),(.62,.6,.5))],bias=(-.5,0))
def pebB(): return _p(212,'pB',[((-.35,.46,.4),(-.5,.62,.6))],bias=(.4,-.4))
def pebC(): return _p(223,'pC',[((.1,.50,-.5),(.1,.72,-.68))],bias=(0,.6))
ALL=['rockB','rockC','rockD','rockE','rockF','rockG','pebA','pebB','pebC']
SCALE=lambda k: 1/.75 if k.startswith('peb') else 1/1.5
def make(k): r,kw=globals()[k](); return H.hew(r,**kw)
OUT=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'hero_hew.wasm')
def build(names=None):
  import heropack as W,os; N=W.read(OUT) if names and os.path.exists(OUT) else {}
  for k in names or ALL:
    o=make(k); s=SCALE(k)
    for a,b in(('near',k),('far',k+'_f')): P,F,n,C=o[a]; N[b]=dict(p=(P*s).astype('<f4'),n=np.c_[np.round(n*127),np.zeros(len(P))].astype('i1'),u=np.zeros((len(P),2),'<u2'),c=np.clip(C,0,255).astype('u1'),i=F.astype('<u2'))
    print(k,*[f"{len(N[x]['i'])} 面 {len(N[x]['p'])} 点" for x in(k,k+'_f')],flush=True)
  for m in N.values():   # 没用到的点丢掉，算不出朝向的朝上
    F=np.asarray(m['i']).reshape(-1,3); u,i=np.unique(F,return_inverse=True); m['i']=i.reshape(-1,3).astype('<u2'); [m.__setitem__(x,m[x][u].copy()) for x in 'pnuc']; b=np.abs(m['n'][:,:3].astype(int)).max(1)<20; m['n'][b,:3]=(0,127,0)
  bad=W.check(N); print(*bad,sep='\n'); W.write(OUT,N); print(OUT,os.path.getsize(OUT)//1024,'KB'); return len(bad)
def moss(names=None):
  import heropack as W; N=W.read(OUT)
  for k in names or ALL:
    r,kw=globals()[k](); N[k],N[k+'_f']=H.remoss(N[k],N[k+'_f'],SCALE(k),kw['seed']+3,**kw['moss_kw']); print(k,len(N[k]['i']),'面',len(N[k]['p']),'点，远',len(N[k+'_f']['i']),flush=True)
  for m in N.values(): b=np.abs(m['n'][:,:3].astype(int)).max(1)<20; m['n'][b,:3]=(0,127,0)
  _trim(N); bad=W.check(N); print(*bad,sep='\n'); W.write(OUT,N); return len(bad)
def _trim(N,low=.27):
  """插在薄苔上的绒毛小片拿掉：那里的苔会被裁掉露出石头，只剩小片的尖，近看是一颗颗黑点。别的一点不动，重复跑结果一样"""
  for k,m in N.items():
    i=np.asarray(m['i']).reshape(-1,3).astype(int); b=m['c'][:,2].astype(int); one=(np.bincount(i.ravel(),minlength=len(b))==1)[i].all(1); bad=one&(b[i].min(1)>79)&(b[i].min(1)<84+22*low)
    if bad.any(): u,j=np.unique(i[~bad],return_inverse=True); m['i']=j.reshape(-1,3).astype('<u2'); [m.__setitem__(x,m[x][u].copy()) for x in 'pnuc']
    print(k,'拿掉小片',int(bad.sum()),'剩',len(m['i']),'面')
def trim():
  import heropack as W; N=W.read(OUT); _trim(N); bad=W.check(N); print(*bad,sep='\n'); W.write(OUT,N); return len(bad)
def put(files):
  import heropack as W,os; N=W.read(OUT)
  for f in files:
    R=W.read(f); hit=[k for k in R if k in N]
    for k in hit: R[k]=N[k]
    if hit: W.write(f+'.new',R); os.replace(f+'.new',f)
    print(f,len(hit),'块换新' if hit else '没有要换的')
if __name__=='__main__':
  import sys
  a=sys.argv[1:]
  if a[:1]==['build']: sys.exit(build(a[1:])>0)
  if a[:1]==['moss']: sys.exit(moss(a[1:])>0)
  if a[:1]==['trim']: sys.exit(trim()>0)
  if a[:1]==['put'] and len(a)>1: put(a[1:])
  else: sys.exit(__doc__)
