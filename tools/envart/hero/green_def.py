#!/usr/bin/env python3
"""草、柳树、睡莲（通用精修）→ site/models/hero_v1/green.wasm。
草 kind='grass'：grass / grass_b 密草，grassT 高草，grassS / grassS_b 路边短草；带 F 的是远模（叶子少、宽一点）。顶点色 R 遮蔽、G 摇、B 每片叶子的随机数、A 根 0 梢 1；uv.x 横过叶面 0–1。
柳树 kind='hshr' 加 hero_willow.ts：willowA / willowB 两个样子和远模，树干由 trunk_bl.py 的办法雕好存在 trunks/。睡莲 kind='hlow'：lilyA / lilyB（带一朵花）。贴图格子见 green_paint.py。
用法：python3 green_def.py [trunk]   （带 trunk 先重雕柳树干，要 Blender）"""
import os,sys,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import heropack,trees_def as td
from low_def import CARP,BLOOM
M,nz=td.M,td.nz; PAD=(897/1024,769/1024,1023/1024,895/1024)
# ---------------- 草 ----------------
def grass(T,far=False):
  """一丛草：叶子细、根上一两厘米最宽，先直后弯，长短粗细都不一样；外圈往外倒，中间直一点"""
  r=np.random.default_rng(T['seed']); m=M(); n=int(T['n']*(.42 if far else 1)); fl_=0 if far else T.get('fill',0)
  for k in range(n+fl_):   # 最后 fill 片是贴地的矮草，散得更开，盖住丛和丛之间露出来的平地
    lo=k>=n; a=k*2.39996+r.normal(0,.35); q=np.sqrt((k+.5)/n) if not lo else r.uniform(.8,1.75); b=np.array([np.cos(a),0,np.sin(a)])*q*T['R']; L=T['L']*(r.uniform(.24,.42) if lo else r.uniform(.55,1.12)*(1.05-.22*q))*(1.08 if far else 1); q=min(q,1.); w=T['w']*r.uniform(.75,1.2)*(2.3 if far else 1); th=a+r.normal(0,.7); out=np.array([np.cos(th),0,np.sin(th)]); ln=(.16+.42*q)*r.uniform(.6,1.3)*T.get('lean',1.); fa=th+np.pi/2+r.normal(0,.5); X=np.array([np.cos(fa),0,np.sin(fa)]); t=np.array([0,.55,1]) if far else np.array([0,.36,.72,1]) if T.get('seg',2)>2 else np.array([0,.48,1]); C=b+out*(ln*L*(t**1.9))[:,None]+np.array([0,1.,0])*(L*(t-.30*ln*t**2.2))[:,None]-[0,.05,0]; W=w*np.interp(t,[0,.3,.75,1],[.80,1.,.66,0 if far else .24]); N=nz(out*(.30+.25*t[:,None])+[0,.85,0]); g=r.random(); P=[];Nn=[];U=[];Cc=[]
    for i in range(len(t)):
      for s in((-1,1) if i<len(t)-1 or not far else (0,)): P.append(C[i]+X*s*W[i]/2); Nn.append(nz(N[i]+X*s*.35)); U.append((.5+.5*s,t[i])); Cc.append([.27+.66*min(1,t[i]*1.4),t[i]**1.6*T.get('sway',1.),g,t[i]])
    I=[]
    for i in range(len(t)-2): j=2*i; I+=[[j,j+2,j+1],[j+1,j+2,j+3]]
    j=2*(len(t)-2); I+=[[j,j+2,j+1]] if far else [[j,j+2,j+1],[j+1,j+2,j+3]]; m.add(P,Nn,U,Cc,I)   # 尖上留一点宽度：收成一根针，远一点就断成一串黑点
  return m.out()
GRASS={'grass':dict(seed=3,fill=10,n=21,R=.25,L=.37,w=.023),'grass_b':dict(seed=8,fill=10,n=20,R=.27,L=.33,w=.024),'grassT':dict(seed=21,n=16,R=.17,L=.66,w=.021,seg=3,lean=1.15),'grassS':dict(seed=33,n=14,R=.15,L=.12,w=.014,lean=1.3,sway=.5),'grassS_b':dict(seed=39,n=13,R=.17,L=.10,w=.015,lean=1.5,sway=.5)}
# ---------------- 柳树 ----------------
WT=dict(seed=41,h=4.0,lean=(.45,.25),r=.44,roots=5,flare=.8,fork=2.3,gap=1.2,rise=.95,card=1.,per=1,pads=[(10,1.9,5.5,1.2,.8,[]),(75,1.7,5.9,1.1,.8,[]),(135,2.0,5.4,1.2,.8,[]),(200,1.8,5.8,1.2,.8,[]),(262,2.0,5.5,1.1,.8,[]),(318,1.7,6.0,1.1,.8,[]),(0,.3,6.9,1.1,.9,[])])
WB=dict(WT,seed=58,h=3.6,lean=(-.75,.35),r=.48,pads=[(a+28,ra*(1.08 if k%2 else .92),h+(.25 if k%2 else -.2),s,t,l) for k,(a,ra,h,s,t,l) in enumerate(WT['pads'])])
WIL={'willowA':(WT,'treeW_a'),'willowB':(WB,'treeW_b')}
TUF=(12/1024,2/512,500/1024,492/512); CUR=[(513/1024,1/512,767/1024,511/512),(769/1024,1/512,1023/1024,511/512)]   # hero_willow.webp：枝叶团、两张帘子
def willow(T,nm,far=False):
  """树冠 = 八团叶子（球面上布竖长的叶簇，上亮下暗）；外面挂三圈帘子，一张帘子上画着十来根细柳条，成绺、长短不齐，留几道缝看得见树干"""
  r=np.random.default_rng(T['seed']); m=M(); lean=np.array([T['lean'][0],0,T['lean'][1]]); cen=np.array([0,4.75,0])+lean*1.1
  if far:
    P=td.bez(np.array([0,-.3,0]),np.array([-.3*lean[0],T['h']*.5,-.3*lean[2]]),np.array([0,T['h']+1.2,0])+lean,5); td.tube(m,P,T['r']*np.array([1.5,.9,.7,.5,.1]),6,2,np.array([.5,.8,.7,.4,.2]),shape=lambda a,k:1.)
  else: td.carved(m,nm,dict(T,_all=None))
  ph=r.uniform(0,6.28); B=[(cen+[0,1.45,0],1.35)]
  for k in range(7): az=ph+k*6.2832/7+r.normal(0,.13); R=r.uniform(1.95,2.45); B.append((cen+[np.cos(az)*R,.62+r.uniform(-.30,.38),np.sin(az)*R],r.uniform(1.05,1.32)))
  for c0,br in B:   # 叶团
    n=9 if far else 24; g0=r.uniform(-.12,.12)
    for k in range(n):
      yy=1-1.70*(k+.5)/n; q=np.sqrt(max(0,1-yy*yy)); az=k*2.39996+r.normal(0,.2); d=np.array([np.cos(az)*q,yy,np.sin(az)*q]); p=c0+d*br*[1,.74,1]*r.uniform(.72,.98); o=nz(d*[1,.35,1]+r.normal(0,.22,3)); X=nz(np.cross([0,1,.01],o)); Y=nz(np.cross(o,X)); h_=np.array([p[0]-cen[0],0,p[2]-cen[2]])+1e-3; T_=nz(-h_/np.linalg.norm(h_)*np.clip(d[1]*1.3,0,1)+np.array([0,1.-.75*np.clip(d[1],0,1),0])); T_=nz(T_-o*(T_@o)); Y=nz(T_+X*r.normal(0,.12)); X=nz(np.cross(Y,o));   # 枝条都从树心往外、往下流，从上面看不会一把把扇子朝各个方向
      w=(1.02 if not far else 1.6)*r.uniform(.8,1.15); h=w*1.18; g=np.clip(.55+g0+r.uniform(-.35,.35),0,1); fl=r.choice([-1,1]); P=[];N=[];U=[];C=[]
      for sx,sy in((-1,1),(1,1),(1,-1),(-1,-1),(0,0)):
        c=p+X*sx*w/2+Y*sy*h/2+(o*.16*w if sx==0 else 0)-(o*.10 if sy<0 else 0)*np.ones(3); P.append(c); N.append(nz(.60*nz(c-c0)+.35*nz((c-cen)*[1,1.25,1])+[0,.42,0])); U.append((TUF[0]+(TUF[2]-TUF[0])*(.5+.5*sx*fl),TUF[1]+(TUF[3]-TUF[1])*(.5-.5*sy))); hh=np.clip((c[1]-4.2)/2.6,0,1); C.append([np.clip(.58+.36*hh+.24*np.clip(nz(c-c0)[1],-.6,1)+.10*np.hypot(*(c-cen)[[0,2]])/3.4,.22,1),.22+.12*r.random(),g,1])
      m.add(P,N,U,C,[[0,4,1],[1,4,2],[2,4,3],[3,4,0]])
  for ring,(rad,yt,n,ln) in enumerate(((3.30,5.35,13 if far else 24,3.9),(2.55,5.75,7 if far else 11,3.5),(1.55,6.0,3 if far else 6,2.7))):   # 帘子
    bu=r.permutation(np.linspace(.50,1.16,9)); jr=r.uniform(-.42,.34,9); f0=r.uniform(0,1)
    for k in range(n):
      j=int((k/n*9+f0))%9; az=(k+ring*.5)*6.2832/n; cj=((j+.5)-f0)/9*6.2832; az=az+.52*((cj-az+np.pi)%(2*np.pi)-np.pi)+r.normal(0,.05); 
      if ring==0 and not far and k%7 in(3,): continue
      o=np.array([np.cos(az),0,np.sin(az)]); X=np.array([-o[2],0,o[0]]); tw=r.normal(0,.30); X=nz(X*np.cos(tw)+o*np.sin(tw)); R=rad*r.uniform(.92,1.08)+jr[j]; w=(.62 if not far else .95)*r.uniform(.8,1.15); cu=CUR[r.integers(2)]; L=min(ln*1.28*r.uniform(.66,1.16)*bu[j],yt-r.uniform(.25,1.0)); top=yt+.35*np.sin(j*2.4)+r.uniform(.05,.75); g=.30+.45*r.random(); fl=r.choice([-1,1]); P=[];N=[];U=[];C=[]; ts=(0,.07,.16,.30,.62,1.) if not far else (0,.12,.35,1.)
      for t in ts:
        c=cen*[1,0,1]+o*R*(.62+.38*(1-np.exp(-t*8.5)))+[0,top+.42*(1-np.exp(-t*14))*np.exp(-t*3.)-L*t,0]
        for sx in(-1,1): P.append(c+X*sx*w*(1-.15*t)); N.append(nz((c-cen)*[1,0,1]/3.+X*sx*.35+[0,.75-.55*t,0])); U.append((cu[0]+(cu[2]-cu[0])*(.5+.5*sx*fl),cu[1]+(cu[3]-cu[1])*t)); C.append([np.clip((.92,.68,.52)[ring]*(1-(.42 if not far else .46)*t),.2 if not far else .3,1),.18+.68*t,g,1])
      m.add(P,N,U,C,[x for q in range(len(ts)-1) for x in([2*q,2*q+2,2*q+1],[2*q+1,2*q+2,2*q+3])])
  return m.out()
# ---------------- 睡莲 ----------------
def lily(T,far=False):
  """几张圆叶叠着浮在水面：叶面微微碟形、边翘起来，底下一圈暗的当厚度和水影；可以开一朵花"""
  r=np.random.default_rng(T['seed']); m=M(); uc,vc,ur=(PAD[0]+PAD[2])/2,(PAD[1]+PAD[3])/2,(PAD[2]-PAD[0])/2; n=12
  for k,(x,z,R) in enumerate(T['pads']):
    x,z=x*1.17,z*1.17; y=.012+.019*k; yaw=r.uniform(0,6.28); tx,tz=r.normal(0,.016,2); g=r.uniform(.25,.95); pk=(.62,.92,.44,.78,.52,.86,.60)[k%7]   # 一张一个深浅，中间暗、边上翘起来亮一圈
    for lay in(0,1):   # 0 底下的影子 / 厚度，1 叶面
      P=[];N=[];U=[];C=[]; s=1.05 if lay==0 else 1.; dy=-.012 if lay==0 else 0; ox=(.035,.05) if lay==0 else (0,0)
      for q,h in((0,-.004),(.62,-.002),(1.,.020+.010*r.random())) if lay else ((0,0),(1.,0)):
        for i in range(n if q else 1):
          a=i*2*np.pi/n; hh=h*(1+.6*np.sin(a*3+k)) if q==1. and lay else h; c,s_=np.cos(a+yaw)*q*R*s,np.sin(a+yaw)*q*R*s; P.append((x+c+ox[0],y+dy+hh+(tx*c+tz*s_ if lay else 0),z+s_+ox[1])); N.append(nz(np.array([-np.cos(a+yaw)*.30*q,1,-np.sin(a+yaw)*.30*q]))); U.append((uc+ur*np.cos(a)*q,vc+ur*np.sin(a)*q)); C.append([.10 if lay==0 else .0+pk*(.62+.30*q)+(.24 if q==1. else 0),.0,g if lay else 0.,1])
      I=[[0,1+(i+1)%n,1+i] for i in range(n)]
      if lay: I+=[t for i in range(n) for t in([1+i,1+(i+1)%n,1+n+i],[1+(i+1)%n,1+n+(i+1)%n,1+n+i])]
      m.add(P,N,U,C,I)
  if T.get('fl'):
    x,z=np.array(T['fl'])*1.17; bu=lambda u,v:(BLOOM[0]+(BLOOM[2]-BLOOM[0])*u,BLOOM[1]+(BLOOM[3]-BLOOM[1])*v)
    for ring,(nn,L,el,w) in enumerate(((8,.17,.42,.060),(7,.14,.85,.052),(5,.10,1.20,.040))):
      for i in range(nn):
        a=(i+.5*ring)*2*np.pi/nn; o=np.array([np.cos(a),0,np.sin(a)]); X=np.array([-o[2],0,o[0]]); b=np.array([x,.075+.012*ring,z])+o*.018; tip=b+o*L*np.cos(el)+[0,L*np.sin(el),0]; md=b+(tip-b)*.55-np.array([0,.012,0]); no=nz(-o*.4+[0,1,0]); m.add([b,md-X*w/2,md+X*w/2,tip],np.tile(no,(4,1)),[bu(.5,.42),bu(.40,.26),bu(.60,.26),bu(.5,.08)],np.c_[[.55,.85,.85,1.],np.zeros(4),np.full(4,.6),np.ones(4)],[[0,2,1],[1,2,3]])
  return m.out()
LILY={'lilyA':dict(seed=5,fl=(-.30,.12),pads=[(0,0,.36),(.52,.22,.30),(-.34,.46,.27),(.22,-.50,.33),(-.52,-.22,.24),(.66,-.28,.19),(-.10,.78,.17)]),'lilyB':dict(seed=9,pads=[(.05,.02,.33),(-.48,.20,.29),(.42,.40,.25),(-.20,-.48,.28),(.56,-.20,.20),(-.62,-.30,.15)])}
def build():
  R={}
  for k,T in GRASS.items(): R[k]=grass(T); R[k+'F']=grass(T,True)
  for k,(T,n) in WIL.items(): R[k]=willow(T,n); R[k+'F']=willow(T,n,True)
  for k,T in LILY.items(): R[k]=lily(T)
  for k,m in R.items(): print(k,len(m['p']),'点',len(m['i']),'面',np.round(m['p'].min(0),2),np.round(m['p'].max(0),2))
  return R
if __name__=='__main__':
  if 'trunk' in sys.argv:
    import trunk_bl as tb; tb.FACES['W']=900; tb.VOX['W']=.034
    for T,n in WIL.values(): tb.sculpt(n,T)
  R=build(); f=H+'/../../../site/models/hero_v1/green.wasm'; heropack.write(f,R); print(heropack.check(R) or '检查通过',os.path.getsize(f)//1024,'KB')
