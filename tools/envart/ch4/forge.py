#!/usr/bin/env python3
"""铁皮、铜件、漆面道具的造型和上色工具（机器人先用，水缸、铜笼子以后接着用）。
造型：板（gplate）、车削（lathe）、管（tube）、棱柱（prism）、弯板（arc）、铆钉（rivet），每条棱都倒圆，倒圆的面记成「棱」，上色时知道哪里该磨掉漆。
上色：每个零件自己展开成一块（单位米），排进一张图集；每个像素都知道自己在空间里的位置、朝向、材质、离棱多远、被挡住多少，再按材质画。
坐标：米，y 朝上。车削的轮廓从下往上写，最后收到轴心，外面自然朝外。"""
import numpy as np, cv2, math, json, struct
from numba import njit, prange
J=dict(fastmath=True,cache=True)
nz=lambda v: np.asarray(v,float)/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
V=lambda *a: np.array(a,float)
def smooth(P,n):
  from scipy.interpolate import CubicSpline
  P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.5)]; q=CubicSpline(d,P)(np.linspace(0,d[-1],n*8+1)); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; f=np.linspace(0,l[-1],n+1); return np.stack([np.interp(f,l,q[:,k]) for k in range(P.shape[1])],-1)
def rr(w,h,r,n=5,m=2):
  """圆角方框（半宽、半高、圆角），逆时针；m：直边上多分几段"""
  P=[]
  for cx,cy,a in((w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)):
    t=np.radians(a+np.linspace(0,90,n+1)); P.append(np.stack([cx+r*np.cos(t),cy+r*np.sin(t)],-1))
  Q=[]
  for i in range(4): a,b=P[i][-1],P[(i+1)%4][0]; Q.append(P[i]); Q.append(a+(b-a)*np.linspace(0,1,m+2)[1:-1,None])
  Q=np.concatenate(Q); keep=np.linalg.norm(Q-np.roll(Q,1,0),axis=1)>1e-6; return Q[keep]
circ=lambda r,n=24: np.stack([r*np.cos(np.arange(n)*2*np.pi/n),r*np.sin(np.arange(n)*2*np.pi/n)],-1)
def onrm(P):
  """闭合外形每个点朝外的方向（逆时针）"""
  e=np.roll(P,-1,0)-P; n=nz(np.stack([e[:,1],-e[:,0]],-1)); return nz(n+np.roll(n,1,0))
def perp(c):
  c=nz(c); a=nz(np.cross([0,1.,0] if abs(c[1])<.9 else [0,0,1.],c)); return a,np.cross(c,a),c

class Forge:
  def __init__(s,q=1.): s.C=[];s.q=q;s.grp='a';s.drip=[];s.M=None;s.sfx='';s.only=None
  def n(s,k,lo=4): return max(lo,int(round(k*s.q)))
  def add(s,key,P,N,U,F,mat,edge=None,dens=180,tag=None):
    """edge：每个三角形是不是棱（1 凸 -1 凹）；同一个 key 的零件共用一块图（只画第一份）"""
    P,N,U=(np.asarray(a,float) for a in(P,N,U)); F=np.asarray(F,int).reshape(-1,3); a,b,c=(P[F[:,j]] for j in range(3)); fn=np.cross(b-a,c-a); ok=np.linalg.norm(fn,axis=1)>1e-10; fl=(fn*N[F].sum(1)).sum(1)<0; F=np.where(fl[:,None],F[:,::-1],F); m=np.broadcast_to(np.asarray(mat),(len(F),)); e=np.zeros(len(F)) if edge is None else np.asarray(edge,float)
    if s.M is not None: P=P@s.M[:3,:3].T+s.M[:3,3]; N=N@s.M[:3,:3].T
    s.C.append(dict(key=key,P=P,N=nz(N),U=U,F=F[ok],mat=m[ok],edge=e[ok],dens=dens,tag=tag,grp=s.grp))
  def at(s,o,rot=None):
    M=np.eye(4); M[:3,3]=o;
    if rot is not None: M[:3,:3]=rot
    return M
  # ---- 板：外形 out（逆时针）沿 C 方向凸出 depth，前沿倒圆 bev
  def gplate(s,key,out,o,A,B,depth,bev,mat,nb=2,rings=(1.,.62,.28),dens=180,tag=None,side=None,sidemat=None,dome=0.,back=False):
    if not dome: rings=(1.,)
    wear=1 if bev<.07 else 0   # 大圆边不算「棱」，不然整条边都会画成磨掉漆
    A,B=nz(A),nz(B); C=np.cross(A,B); o=np.asarray(o,float); out=np.asarray(out,float); nn=onrm(out); n=len(out); nb=s.n(nb,1); bev=min(bev,depth*.98); ins=out-nn*bev; c=(ins.max(0)+ins.min(0))/2; W=lambda q,h: o+q[:,:1]*A+q[:,1:]*B+np.reshape(h,(-1,1))*C; R=np.abs(ins-c).max()
    P=[];N=[];U=[];F=[];E=[];k=0; f3=lambda v: v[:,:1]*A+v[:,1:]*B
    rows=[]
    for t in rings[::-1]: q=c+(ins-c)*t; h=depth+dome*(1-(t*t)); sl=2*dome*t/max(R,1e-6); rows.append((W(q,np.full(n,h)),nz(C+f3(nz(ins-c))*sl),q,0))
    P=[W(c[None],[depth+dome])];N=[C[None]];U=[c[None]]; k=1; F=[(0,1+j,1+(j+1)%n) for j in range(n)];E=[0]*n
    for j in range(1,nb+1): a=j/nb*np.pi/2; q=ins+nn*bev*math.sin(a); rows.append((W(q,np.full(n,depth-bev*(1-math.cos(a)))),nz(f3(nn)*math.sin(a)+C*math.cos(a)),ins+nn*bev*a,1))
    pl=side is None and depth>bev*1.02
    if pl: rows.append((W(out,np.zeros(n)),f3(nn),ins+nn*(bev*np.pi/2+depth-bev),2))
    for r,(p,m,u,e) in enumerate(rows):
      P.append(p);N.append(m);U.append(u)
      if r:
        a=k-n
        for j in range(n): j2=(j+1)%n; F+=[(a+j,k+j,a+j2),(a+j2,k+j,k+j2)]; E+=[wear if e==1 else 0]*2
      k+=n
    F=np.array(F); mt=np.full(len(F),mat)
    if pl and sidemat is not None: mt[-2*n:]=sidemat
    s.add(key,np.concatenate(P),np.concatenate(N),np.concatenate(U),F,mt,E,dens,tag)
    if side: s.wallz(key+'_s',out,nn,W,0,depth-bev,sidemat if sidemat is not None else mat,side,f3)
  def wallz(s,key,out,nn,W,h0,h1,mat,dens,f3,parts=1):
    n=len(out); q=np.r_[out,out[:1]]; m=np.r_[nn,nn[:1]]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; P=np.concatenate([W(q,np.full(n+1,h)) for h in(h0,h1)]); N=np.concatenate([f3(m)]*2); U=np.concatenate([np.stack([l,np.full(n+1,h)],-1) for h in(h0,h1)]); F=[]
    for j in range(n): F+=[(j,j+1,n+1+j),(j+1,n+2+j,n+1+j)]
    s.add(key,P,N,U,F,mat,None,dens)
  def rplate(s,key,o,hw,hh,r,depth,bev,mat,A=(1,0,0),B=(0,1,0),**k): s.gplate(key,rr(hw,hh,r,s.n(k.pop('nc',3),1),k.pop('m',0)),o,A,B,depth,bev,mat,**k)
  # ---- 棱柱：平面外形（x, z 朝前为 +z）往上拉；四面各一块图，密度分 前、侧、后
  def prism(s,key,w,d,r,y0,y1,mat,b1=.03,b0=.0,dens=(200,130,60),o=(0,0),nc=6,tag=None,ny=1,cap=(0,0)):
    """cap：上、下沿往里收多宽的一圈平面（罩在别的箱子外面时补上，不然从缝里看穿）"""
    out=rr(w,d,r,max(2,2*round(nc*s.q/2)),0); nn=onrm(out); n=len(out); nb=s.n(3,1); ys=[]
    if b0>0: ys+=[(y0+b0*(1-math.cos(a)) if 0 else y0+b0-b0*math.cos(a),-b0+b0*math.sin(a),-math.cos(a),math.sin(a),1) for a in np.linspace(0,np.pi/2,nb+1)]
    else: ys+=[(y0,0,0,1,0)]
    for t in np.linspace(0,1,ny+1)[1:-1]: ys.append((y0+b0+(y1-b1-y0-b0)*t,0,0,1,0))
    if b1>0: ys+=[(y1-b1+b1*math.sin(a),-b1+b1*math.cos(a),math.sin(a),math.cos(a),1) for a in np.linspace(0,np.pi/2,nb+1)]
    else: ys+=[(y1,0,0,1,0)]
    if cap[0]: ys.append((y1,-b1-cap[0],1.,0.,0))
    if cap[1]: ys.insert(0,(y0,-b0-cap[1],-1.,0.,0))
    ang=np.degrees(np.arctan2(nn[:,1],nn[:,0]))%360   # 0 右 90 前 180 左 270 后
    for nm,a0,dn in(('F',90,dens[0]),('L',180,dens[1]),('B',270,dens[2]),('R',0,dens[1])):
      da=(ang-a0+180)%360-180; i=np.nonzero(np.abs(da)<=45.01)[0]; g=np.nonzero(np.diff(i)>1)[0]; i=np.r_[i[g[0]+1:],i[:g[0]+1]] if len(g) else i; q,m=out[i],nn[i]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; l-=l[-1]/2; k=len(i); P=[];N=[];U=[];F=[];E=[]; yy=0.
      if dn<=0: continue
      for r_,(y,off,ny_,no,e) in enumerate(ys):
        if r_: yy+=math.hypot(y-ys[r_-1][0],off-ys[r_-1][1])
        z=q+m*off; P.append(np.stack([o[0]+z[:,0],np.full(k,y),o[1]+z[:,1]],-1)); N.append(np.stack([m[:,0]*no,np.full(k,ny_),m[:,1]*no],-1)); U.append(np.stack([l,np.full(k,y0+yy)],-1))
        if r_:
          ed=1 if e and ys[r_-1][4] else 0
          for j in range(k-1): a=(r_-1)*k+j; F+=[(a,a+1,a+k),(a+1,a+k+1,a+k)]; E+=[ed]*2
      s.add(key+nm,np.concatenate(P),np.concatenate(N),np.concatenate(U),F,mat,E,dn,(tag+nm) if tag else None)
  # ---- 车削
  def lathe(s,key,prof,o,axis,mat,seg=24,mode='strip',dens=180,tag=None,b=.012,mod=None,span=None,sharp=24,nb=1):
    """prof：[(半径, 高, 可选材质)…]，材质写在这一段的起点上；mode：strip 展成长条，disc 摊成圆（正面看的东西用）。mod(角, 第几点的 t)→半径倍数（喇叭花边）"""
    A,B,C=perp(axis); o=np.asarray(o,float); pr=[(p[0],p[1]) for p in prof]; pr=np.array(pr,float); ms=[];m=mat
    for p in prof[:-1]: m=p[2] if len(p)>2 else m; ms.append(m)
    d=np.diff(pr,axis=0); L=np.linalg.norm(d,axis=1); sn=np.stack([d[:,1],-d[:,0]],-1)/np.maximum(L,1e-9)[:,None]; K=[(pr[0],sn[0],0,ms[0])]; nb=s.n(nb,1)   # (点, 法线, 这一段是不是棱, 这一段材质)：段 = 上一点到这一点
    for i in range(1,len(pr)-1):
      c=np.clip(sn[i-1]@sn[i],-1,1); an=math.degrees(math.acos(c))
      if an>sharp and pr[i][0]>1e-4:
        bb=min(b,L[i-1]*.42,L[i]*.42); p0=pr[i]-d[i-1]/L[i-1]*bb; p1=pr[i]+d[i]/L[i]*bb; cv=1 if (sn[i-1][0]*sn[i][1]-sn[i-1][1]*sn[i][0])>0 else -1; K.append((p0,sn[i-1],0,ms[i-1]))
        for j in range(1,nb+1): t=j/nb; p=(1-t)**2*p0+2*t*(1-t)*pr[i]+t*t*p1; K.append((p,nz(sn[i-1]*(1-t)+sn[i]*t),cv,ms[i-1] if t<=.5 else ms[i]))
      else: K.append((pr[i],nz(sn[i-1]*L[i]+sn[i]*L[i-1]),0,ms[i-1]))
    K.append((pr[-1],sn[-1],0,ms[-1])); n=len(K); seg=s.n(seg,6); sp=span or(0,360); full=abs(sp[1]-sp[0])>=359.9; th=np.radians(np.linspace(sp[0],sp[1],seg+1)); Q=np.array([k[0] for k in K]); Nn=np.array([k[1] for k in K]); al=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    T=al/max(al[-1],1e-9); P=[];N=[];U=[]; rm=Q[:,0].max()
    for i in range(n):
      r=Q[i,0]*(mod(th,T[i]) if mod else 1.); dirs=np.cos(th)[:,None]*A+np.sin(th)[:,None]*B; P.append(o+dirs*np.reshape(r*np.ones(len(th)),(-1,1))+C*Q[i,1]); N.append(dirs*Nn[i,0]+C*Nn[i,1])
      if mode=='disc': q=al[-1]-al[i]+Q[-1,0]; U.append(np.stack([np.cos(th)*q,np.sin(th)*q],-1))
      else: U.append(np.stack([th*rm,np.full(len(th),al[i])],-1))
    w=seg+1; F=[];E=[];MT=[]
    for i in range(n-1):
      for j in range(seg): a=i*w+j; F+=[(a,a+1,a+w),(a+1,a+w+1,a+w)]; E+=[K[i+1][2]]*2; MT+=[K[i+1][3]]*2
    P=np.concatenate(P); N=np.concatenate(N)
    if mod is not None:   # 半径跟着角度变：法线重新算
      G=P.reshape(n,w,3); du=np.roll(G[:,:-1],-1,1)-np.roll(G[:,:-1],1,1); du=np.concatenate([du,du[:,:1]],1); dv=np.gradient(G,axis=0); M=nz(np.cross(du,dv)); M*=np.where((M*N.reshape(n,w,3)).sum(-1,keepdims=True)<0,-1,1); M=M.reshape(-1,3); N=np.where(np.linalg.norm(M,axis=1,keepdims=True)<.5,N,M)   # 轴心上算不出来的还用原来的
    s.add(key,P,N,np.concatenate(U),F,np.array(MT),E,dens,tag); return s
  def tube(s,key,path,r,mat,seg=10,dens=150,cap=True,n=None,tag=None,flat=1.,closed=False):
    path=np.asarray(path,float); p=path if n is None else smooth(path,s.n(n,3)); m=len(p); R=np.broadcast_to(np.asarray(r,float),(m,)).copy() if np.ndim(r)==0 or len(r)==m else np.interp(np.linspace(0,1,m),np.linspace(0,1,len(r)),r); t=nz(np.gradient(p,axis=0)) if not closed else nz(np.roll(p,-1,0)-np.roll(p,1,0)); a=perp(t[0])[0]; P=[];N=[];U=[]; seg=s.n(seg,4); th=np.linspace(0,2*np.pi,seg+1); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; rm=R.max(); rows=[]
    for i in range(m): a=nz(a-t[i]*(a@t[i])); b=np.cross(t[i],a); d=np.cos(th)[:,None]*a+np.sin(th)[:,None]*b*flat; rows.append((p[i]+d*R[i],d,l[i]))
    if closed: rows.append((rows[0][0],rows[0][1],l[-1]+np.linalg.norm(p[0]-p[-1])))
    elif cap: rows=[(np.repeat(p[:1],seg+1,0),-np.repeat(t[:1],seg+1,0),-R[0]),(rows[0][0],nz(rows[0][1]-t[0]*.8),0)]+rows[1:-1]+[(rows[-1][0],nz(rows[-1][1]+t[-1]*.8),l[-1]),(np.repeat(p[-1:],seg+1,0),np.repeat(t[-1:],seg+1,0),l[-1]+R[-1])]
    F=[]; w=seg+1
    for i,(q,d,v) in enumerate(rows):
      P.append(q);N.append(d);U.append(np.stack([th*rm,np.full(w,v)],-1))
      if i:
        for j in range(seg): k=(i-1)*w+j; F+=[(k,k+1,k+w),(k+1,k+w+1,k+w)]
    s.add(key,np.concatenate(P),np.concatenate(N),np.concatenate(U),F,mat,None,dens,tag)
  def arc(s,key,o,r,a0,a1,z0,z1,mat,lip=.04,seg=12,dens=150,edgemat=None,th=.02):
    """弯板（挡泥板、眼睛上的小雨檐）：绕 z 轴的一段圆弧，从 z0 伸到 z1，前沿往下卷一道"""
    o=np.asarray(o,float); t=np.radians(np.linspace(a0,a1,s.n(seg,4)+1)); D=np.stack([np.cos(t),np.sin(t),0*t],-1); ro=[(r,z0,0,1.,0.),(r,z1-lip*.5,0,1.,0.),(r-lip*.15,z1-lip*.12,1,.7,.7),(r-lip*.5,z1,1,.1,1.),(r-lip,z1,1,0.,1.),(r-lip-.004,z1-th,0,-1.,0.),(r-th,z0,0,-1.,0.)]; P=[];N=[];U=[];F=[];E=[];MT=[]; v=0; w=len(t)
    for i,(q,z,e,nr,nz_) in enumerate(ro):
      if i: v+=math.hypot(q-ro[i-1][0],z-ro[i-1][1])
      P.append(o+D*q+V(0,0,z)); N.append(nz(D*nr+V(0,0,nz_))); U.append(np.stack([t*r,np.full(w,v)],-1))
      if i:
        for j in range(w-1): a=(i-1)*w+j; F+=[(a,a+1,a+w),(a+1,a+w+1,a+w)]; E+=[1 if e and ro[i-1][2] else 0]*2; MT+=[edgemat if edgemat is not None and e else mat]*2
    s.add(key,np.concatenate(P),np.concatenate(N),np.concatenate(U),F,np.array(MT),E,dens)
  def rivet(s,pts,n,r,mat,drip=0.,hex=False):
    """一排铆钉；drip：往下淌锈印的机会"""
    if s.q<.7: return
    a,b,c=perp(n); g=6; th=np.arange(g)*2*np.pi/g+.3
    for i,p in enumerate(np.atleast_2d(np.asarray(pts,float))):
      rows=[(1.,0.,.95,.3),(.76,.45,.75,.66),(.0,.62,0.,1.)] if not hex else [(1.,0.,1.,0.),(1.,.55,.8,.6),(0.,.62,0.,1.)]; P=[];N=[];U=[];F=[]
      for q,h,u,w in rows: d=np.cos(th)[:,None]*a+np.sin(th)[:,None]*b; P.append(p+d*r*q+c*r*h); N.append(nz(d*u+c*w)); U.append(np.stack([np.cos(th)*q*.02,np.sin(th)*q*.02],-1))
      for k in(0,1):
        for j in range(g): x=k*g+j;y=k*g+(j+1)%g; F+=[(x,y,x+g),(y,y+g,x+g)]
      s.add('rivet%d'%mat,np.concatenate(P),np.concatenate(N),np.concatenate(U),F,mat,None,500)
      h=math.sin(p[0]*91.7+p[1]*47.3+p[2]*33.1)*43758.5; h-=math.floor(h)
      if drip>0 and h<drip: s.drip.append((*p,.012+.014*h/drip,.16+.34*((h*7.7)%1),.7))
# ---------------------------------------------------------------- 排版
def pack(C,W,H,pad=4,rects=None):
  """把每块图排进 W×H；返回 {key:(x,y,缩放密度,u0,v0,转没转)}。rects 给了就照旧的排（远处的简模共用近模的图）"""
  B={}
  for c in C:
    if c['key'] in B: continue
    lo,hi=c['U'].min(0),c['U'].max(0); B[c['key']]=(lo,hi-lo,c['dens'])
  if rects is not None: return rects
  def fit(sc):
    I=[]
    for k,(lo,e,d) in B.items(): w,h=(np.ceil(e*d*sc).astype(int)+2*pad+1); t=h>w; I.append((k,max(w,h),min(w,h),t,lo,d*sc))
    I.sort(key=lambda a:(-a[2],-a[1])); sky=[(0,0,W)]; R={}
    for k,w,h,t,lo,d in I:
      best=None
      for i,(x,y,l) in enumerate(sky):
        if x+w>W: continue
        yy=0;j=i;rem=w
        while rem>0 and j<len(sky): yy=max(yy,sky[j][1]); rem-=sky[j][2] if j>i else sky[j][2]; j+=1
        if yy+h<=H and (best is None or (yy+h,x)<(best[0],best[1])): best=(yy+h,x,yy)
      if best is None: return None
      top,x,y=best; R[k]=(x,y,d,lo[0],lo[1],t); N=[]
      for (a,b,l) in sky:
        e=a+l
        if e<=x or a>=x+w: N.append((a,b,l)); continue
        if a<x: N.append((a,b,x-a))
        if e>x+w: N.append((x+w,b,e-x-w))
      N.append((x,top,w)); N.sort(); sky=[]
      for q in N:
        if sky and sky[-1][1]==q[1] and sky[-1][0]+sky[-1][2]==q[0]: sky[-1]=(sky[-1][0],q[1],sky[-1][2]+q[2])
        else: sky.append(q)
    return R
  a,b=.2,3.; best=None
  for _ in range(16):
    m=(a+b)/2; r=fit(m)
    if r: best=(m,r); a=m
    else: b=m
  use=sum(np.prod(e*d*best[0]) for _,e,d in B.values())/W/H; print('排版：%d 块，密度 ×%.2f，利用率 %.0f%%'%(len(B),best[0],use*100)); return best[1]
def uvpx(c,R,pad=4):
  x,y,d,u0,v0,t=R[c['key']]; q=(c['U']-[u0,v0])*d+pad; return np.stack([x+(q[:,1] if t else q[:,0]),y+(q[:,0] if t else q[:,1])],-1)
@njit(**J)
def raster(uv,F,w,h):
  I=np.full((h,w),-1,np.int32); B=np.zeros((h,w,2),np.float32)
  for t in range(len(F)):
    a,b,c=uv[F[t,0]],uv[F[t,1]],uv[F[t,2]]; x0=max(0,int(min(a[0],b[0],c[0])-1.6)); x1=min(w-1,int(max(a[0],b[0],c[0])+1.6)); y0=max(0,int(min(a[1],b[1],c[1])-1.6)); y1=min(h-1,int(max(a[1],b[1],c[1])+1.6)); D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(D)<1e-9: continue
    m=1.4/math.sqrt(max((b[0]-a[0])**2+(b[1]-a[1])**2,(c[0]-a[0])**2+(c[1]-a[1])**2,1.)); m=min(m,.5)
    for y in range(y0,y1+1):
      for x in range(x0,x1+1):
        px,py=x+.5,y+.5; v=((px-a[0])*(c[1]-a[1])-(c[0]-a[0])*(py-a[1]))/D; q=((b[0]-a[0])*(py-a[1])-(px-a[0])*(b[1]-a[1]))/D; u=1-v-q; lo=min(u,v,q)
        if lo>=0 or (lo>-m and I[y,x]<0): I[y,x]=t; B[y,x,0]=min(max(v,0.),1.); B[y,x,1]=min(max(q,0.),1.)
  return I,B
# ---------------------------------------------------------------- 射线
@njit(**J)
def _split(lo,hi,ce,idx,LO,HI,A,Bn,leaf):
  """中位切分的包围盒树；A≥0 左右子 (A, A+1)，A<0 叶子 (-A-1 起, Bn 个)"""
  st=[(0,0,len(idx))]; nn=1
  while len(st):
    k,a,b=st.pop(); l0=np.array([1e9,1e9,1e9]);h0=-l0;c0=l0.copy();c1=-l0
    for i in range(a,b):
      t=idx[i]
      for j in range(3): l0[j]=min(l0[j],lo[t,j]);h0[j]=max(h0[j],hi[t,j]);c0[j]=min(c0[j],ce[t,j]);c1[j]=max(c1[j],ce[t,j])
    LO[k]=l0;HI[k]=h0; e=c1-c0; ax=int(np.argmax(e))
    if b-a<=leaf or e[ax]<1e-7: A[k]=-a-1;Bn[k]=b-a; continue
    s=idx[a:b].copy(); o=np.argsort(ce[s,ax]); idx[a:b]=s[o]; m=(a+b)//2; A[k]=nn;Bn[k]=0; st.append((nn,a,m)); st.append((nn+1,m,b)); nn+=2
  return nn
def bvh(P,F):
  a,b,c=(P[F[:,j]].astype(np.float64) for j in range(3)); lo=np.minimum(np.minimum(a,b),c)-1e-5; hi=np.maximum(np.maximum(a,b),c)+1e-5; n=len(F); idx=np.arange(n); LO=np.zeros((2*n+2,3));HI=LO.copy();A=np.zeros(2*n+2,np.int64);B=A.copy(); k=_split(lo,hi,(lo+hi)/2,idx,LO,HI,A,B,4); T=np.concatenate([a,b-a,c-a],1)[idx]; return LO[:k],HI[:k],A[:k],B[:k],T
@njit(**J)
def _hit(LO,HI,A,B,T,o0,o1,o2,d0,d1,d2,far):
  i0=1/(d0 if abs(d0)>1e-9 else 1e-9);i1=1/(d1 if abs(d1)>1e-9 else 1e-9);i2=1/(d2 if abs(d2)>1e-9 else 1e-9); st=np.empty(48,np.int64); st[0]=0;n=1;best=far
  while n:
    n-=1;k=st[n]; a=(LO[k,0]-o0)*i0;b=(HI[k,0]-o0)*i0;t0=min(a,b);t1=max(a,b); a=(LO[k,1]-o1)*i1;b=(HI[k,1]-o1)*i1;t0=max(t0,min(a,b));t1=min(t1,max(a,b)); a=(LO[k,2]-o2)*i2;b=(HI[k,2]-o2)*i2;t0=max(t0,min(a,b));t1=min(t1,max(a,b))
    if t1<max(t0,0.) or t0>best: continue
    if A[k]>=0: st[n]=A[k];st[n+1]=A[k]+1;n+=2; continue
    for q in range(-A[k]-1,-A[k]-1+B[k]):
      e=T[q]; px=d1*e[8]-d2*e[7];py=d2*e[6]-d0*e[8];pz=d0*e[7]-d1*e[6]; det=e[3]*px+e[4]*py+e[5]*pz
      if abs(det)<1e-12: continue
      iv=1/det; tx=o0-e[0];ty=o1-e[1];tz=o2-e[2]; u=(tx*px+ty*py+tz*pz)*iv
      if u<0 or u>1: continue
      qx=ty*e[5]-tz*e[4];qy=tz*e[3]-tx*e[5];qz=tx*e[4]-ty*e[3]; v=(d0*qx+d1*qy+d2*qz)*iv
      if v<0 or u+v>1: continue
      t=(e[6]*qx+e[7]*qy+e[8]*qz)*iv
      if t>1e-4 and t<best: best=t
  return best
@njit(parallel=True,**J)
def occ(P,N,tr,D,near,far,gy,seed):
  """每个点两个数：近处（缝里的脏）和远处（大块的暗）被挡住多少；gy 是地面高度"""
  LO,HI,A,B,T=tr; R=np.empty((len(P),2),np.float32); K=len(D)
  for i in prange(len(P)):
    n0,n1,n2=N[i,0],N[i,1],N[i,2]; ax=1. if abs(n0)<.8 else 0.; ay=1-ax; g=n0*ax+n1*ay; t0=ax-n0*g;t1=ay-n1*g;t2=-n2*g; l=math.sqrt(t0*t0+t1*t1+t2*t2); t0/=l;t1/=l;t2/=l; b0=n1*t2-n2*t1;b1=n2*t0-n0*t2;b2=n0*t1-n1*t0; h=math.sin(i*12.9898+seed)*43758.5453; h=(h-math.floor(h))*6.2831853; ch=math.cos(h);sh=math.sin(h); a=0.;b=0.
    for k in range(K):
      u=D[k,0]*ch-D[k,1]*sh; v=D[k,0]*sh+D[k,1]*ch; w=D[k,2]; x=u*t0+v*b0+w*n0;y=u*t1+v*b1+w*n1;z=u*t2+v*b2+w*n2; o0=P[i,0]+n0*.004;o1=P[i,1]+n1*.004;o2=P[i,2]+n2*.004; t=_hit(LO,HI,A,B,T,o0,o1,o2,x,y,z,far)
      f=1-t/far if t<far else 0.
      if y<-1e-3: q=(gy-o1)/y; f=max(f,.75*(1-q/far)) if 0<q<far else f
      b+=f; a+=1-t/near if t<near else 0.
    R[i,0]=1-a/K;R[i,1]=1-b/K
  return R
def hemi(n): k=np.arange(n)+.5; a=k*2.39996; return np.stack([np.sqrt(k/n)*np.cos(a),np.sqrt(k/n)*np.sin(a),np.sqrt(1-k/n)],-1)
# ---------------------------------------------------------------- 噪声
@njit(**J)
def _h(i,j,k):
  n=(i*374761393+j*668265263+k*1274126177)&0xffffffff; n=((n^(n>>13))*1103515245)&0xffffffff; return ((n^(n>>16))&0xffff)/32767.5-1.
@njit(**J)
def _n3(x,y,z):
  i=math.floor(x);j=math.floor(y);k=math.floor(z);u=x-i;v=y-j;w=z-k;i=int(i);j=int(j);k=int(k);u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w)
  a=_h(i,j,k)*(1-u)+_h(i+1,j,k)*u;b=_h(i,j+1,k)*(1-u)+_h(i+1,j+1,k)*u;c=_h(i,j,k+1)*(1-u)+_h(i+1,j,k+1)*u;d=_h(i,j+1,k+1)*(1-u)+_h(i+1,j+1,k+1)*u; return (a*(1-v)+b*v)*(1-w)+(c*(1-v)+d*v)*w
@njit(parallel=True,**J)
def nz3(P,sx,sy,sz,sd,o):
  r=np.empty(len(P),np.float32)
  for i in prange(len(P)):
    x=P[i,0]*sx+sd*1.7;y=P[i,1]*sy-sd*.9;z=P[i,2]*sz+sd*.6;a=.5;t=0.
    for _ in range(o): t+=a*_n3(x,y,z);a*=.5;x=x*2.03+17.1;y=y*2.03-5.3;z=z*2.03+9.7
    r[i]=t
  return r
@njit(parallel=True,**J)
def drips(P,N,S):
  """从铆钉、螺丝往下淌的印子：S 每行 (x, y, z, 宽, 长, 浓)"""
  r=np.zeros(len(P),np.float32)
  for i in prange(len(P)):
    if abs(N[i,1])>.75: continue
    m=0.
    for k in range(len(S)):
      dy=S[k,1]-P[i,1]
      if dy<-.01 or dy>S[k,4]: continue
      dx=P[i,0]-S[k,0];dz=P[i,2]-S[k,2];d=dx*dx+dz*dz
      if d>.01: continue
      t=max(dy,0.)/S[k,4]; w=S[k,3]*(1-.55*t); dd=math.sqrt(d); wb=.010*_n3(P[i,1]*9.,S[k,0]*31.,S[k,2]*17.); q=max(0.,1-(abs(dd-abs(wb)))/w)
      m=max(m,q*(1-t)**.8*S[k,5])
    r[i]=m
  return r
def ramp(t,R): x=[a for a,_ in R]; t=np.clip(t,0,1); return np.stack([np.interp(t,x,[c[k] for _,c in R]) for k in range(3)],-1).astype(np.float32)
srgb=lambda a: np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055)
def write(f,R):
  """和 models.wasm 同一种格式"""
  H={};out=[];z=0
  for k,m in R.items():
    assert np.linalg.norm(m['n'],axis=1).min()>.9 and not np.isnan(m['p']).any(),k+'：有长度为零的法线，画出来会是一片黑'
    d=[m['p'].astype('<f4'),np.c_[np.round(m['n']*127),np.zeros(len(m['p']))].astype('i1'),np.round(np.clip(m['u'],0,1)*65535).astype('<u2'),np.round(np.clip(m['c'],0,1)*255).astype('u1'),m['i'].astype('<u2')]; b=b''.join(x.tobytes() for x in d); b+=b'\0'*(-len(b)%4); assert len(m['p'])<65536,k; H[k]=[z,len(m['p']),int(m['i'].size)]; out.append(b); z+=len(b)
  h=json.dumps(H).encode(); h+=b' '*(-len(h)%4); open(f,'wb').write(struct.pack('<I',len(h))+h+b''.join(out))
