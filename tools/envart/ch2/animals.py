#!/usr/bin/env python3
"""第二章小动物的散步路线（用户 12-29 23:43「动物要会走动」）。
读布点表和地形，在每只动物的家附近找空地（避开树、灌木、石头、栅栏、陡坡、水），连成一圈一圈的路，写进 src/level/ch2_animal_paths.ts。
改过布点就重跑一次；重复跑结果一样。只管外观，没有碰撞。"""
import os,sys,heapq,numpy as np; H_=os.path.dirname(os.path.abspath(__file__)); G=os.path.abspath(H_+'/../../..'); sys.path.insert(0,G+'/tools/envart/hero'); import try_ch1
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import label
W=G+'/site/models/ch2_art_c12/w2/'; b=open(W+'terrain.wasm','rb').read(); h=np.frombuffer(b,'<u4',3); V=np.frombuffer(b,'<f4',h[1]//4,12+h[0]).reshape(-1,3); HH=LinearNDInterpolator(V[:,[0,2]],V[:,1])
P=try_ch1.rd(open(W+'place.wasm','rb').read()); xyz=try_ch1.xyz; rng=np.random.default_rng(5); C=.12
q=xyz(P['mush']); m=np.where(np.hypot(q[:,0]-24.6,q[:,2]+6.6)<.5)[0]   # 这丛红蘑菇老和鹿的脸叠在一起：挪到路线北头外面
if len(m): P['mush']['p'][m[0]][:3]=[round(v*128)+32768 for v in(22.95,float(HH(22.95,-9.7)),-9.7)]; try_ch1.wr(W+'place.wasm',P)
SOLID={'oak':.55,'birch':.28,'pine':.5,'cherry':.5,'willow':.5,'stump':.42,'reef':.8,**{k:.62 for k in P if k.startswith('rock')}}; SOFT={'bushA':.62,'bushB':.46,'fern':.42,'mush':.30}
obs=np.concatenate([np.c_[xyz(P[k])[:,[0,2]],P[k]['p'][:,3]/3000.*w] for k,w in {**SOLID,**SOFT}.items() if k in P])
FN=xyz(P['fence']); fy=P['fence']['y']/255*2*np.pi; FA=np.concatenate([np.c_[FN[:,0]+np.cos(fy)*t,FN[:,2]-np.sin(fy)*t,np.full(len(FN),.12)] for t in np.linspace(-1.4,1.4,9)]); ML=xyz(P['mlog']); my=P['mlog']['y']/255*2*np.pi; MA=np.concatenate([np.c_[ML[:,0]+np.cos(my)*t,ML[:,2]-np.sin(my)*t,np.full(len(ML),.35)] for t in np.linspace(-1.7,1.7,9)]); obs=np.concatenate([obs,FA,MA])
def region(x,z,R,body,box,slope):
    n=int(R/C); gx=x+(np.arange(2*n+1)-n)*C; gz=z+(np.arange(2*n+1)-n)*C; X,Z=np.meshgrid(gx,gz); y=HH(X,Z); near=obs[np.hypot(obs[:,0]-x,obs[:,1]-z)<R*1.5+2]
    d=np.min([np.hypot(X-a,Z-c)-r for a,c,r in near],0) if len(near) else np.full(X.shape,9.); dy,dx=np.gradient(y,C); ok=(d>body)&(np.hypot(dx,dy)<slope)&(np.hypot(X-x,Z-z)<R)&(y>-.15)&(X>box[0])&(X<box[1])&(Z>box[2])&(Z<box[3]); return X,Z,y,d,ok
def astar(ok,cost,a,b_):
    Q=[(0,a)]; g={a:0}; pr={}
    while Q:
        _,u=heapq.heappop(Q)
        if u==b_: break
        for dj in(-1,0,1):
            for di in(-1,0,1):
                v=(u[0]+dj,u[1]+di)
                if (dj or di) and 0<=v[0]<ok.shape[0] and 0<=v[1]<ok.shape[1] and ok[v]:
                    c=g[u]+np.hypot(dj,di)*cost[v]
                    if c<g.get(v,1e9): g[v]=c; pr[v]=u; heapq.heappush(Q,(c+np.hypot(v[0]-b_[0],v[1]-b_[1]),v))
    o=[b_]
    while o[-1]!=a: o.append(pr[o[-1]])
    return o[::-1]
def walk(x,z,R,body,box,slope,N,pull=None):
    X,Z,y,d,ok=region(x,z,R,body,box,slope); L,_=label(ok,np.ones((3,3))); J=np.argwhere(ok); a=J[np.hypot(X[ok]-x,Z[ok]-z).argmin()]; sz=[(L==k).sum() for k in range(1,L.max()+1)]
    k=L[tuple(a)]
    if sz[k-1]<60: k=1+int(np.argmax([s if np.hypot(X[L==i+1]-x,Z[L==i+1]-z).min()<1.6 else 0 for i,s in enumerate(sz)])); J2=np.argwhere(L==k); a=J2[np.hypot(X[L==k]-x,Z[L==k]-z).argmin()]
    ok=L==k; J=np.argwhere(ok); w=np.array([X[tuple(j)] for j in J]),np.array([Z[tuple(j)] for j in J]); pts=[tuple(a)]; dm=np.hypot(w[0]-X[tuple(a)],w[1]-Z[tuple(a)])
    pf=(np.ones(len(J)) if pull is None else 1/(1+pull(*w)))*np.array([.25+.75*(d[tuple(j)]>body+.30) for j in J])   # 停下来的地方要空一点，吃草时头不埋进灌木
    for _ in range(N-1): i=int((dm*pf).argmax()); pts.append(tuple(J[i])); dm=np.minimum(dm,np.hypot(w[0]-w[0][i],w[1]-w[1][i]))
    o=[pts.pop(0)]
    while pts: i=int(np.argmin([np.hypot(q[0]-o[-1][0],q[1]-o[-1][1]) for q in pts])); o.append(pts.pop(i))
    cost=1+1.6/(1+np.maximum(d-body,0)*6); path=[]; st=[]
    for u,v in zip(o,o[1:]+o[:1]): st.append(len(path)); path+=astar(ok,cost,tuple(u),tuple(v))[:-1]
    q=np.array([[X[p],Z[p]] for p in path]); n=len(q); K=np.exp(-.5*(np.arange(-5,6)/2.2)**2); K/=K.sum(); s=sum(np.roll(q,-i,0)*K[i+5] for i in range(-5,6)); return s,st
LF=np.concatenate([np.c_[xyz(P[k])[:,[0,2]],P[k]['p'][:,3]/3000.*w] for k,w in {**SOLID,'bushA':.80,'bushB':.62,'fern':.62}.items() if k in P]+[FA,MA])
def graze(q,side,far=.80,n=2):   # 走到哪儿停下来低头，嘴前面是空草地；side：看的人在哪一边（x），头要侧着给人看
    t=np.roll(q,-6,0)-np.roll(q,6,0); t/=np.maximum(np.hypot(*t.T),1e-6)[:,None]; c=np.min([np.min([np.hypot(q[:,0]+t[:,0]*f-a,q[:,1]+t[:,1]*f-z)-r for a,z,r in LF],0) for f in(far*.7,far)],0)
    v=np.minimum(c,.6)+.35*np.abs(t[:,1])-.10*np.abs(q[:,0]-side); o=[]
    for _ in range(n): i=int(v.argmax()); o.append(i); v[np.hypot(*(q-q[i]).T)<1.6]=-9
    print('  吃草处',[(np.round(q[i],1).tolist(),round(float(c[i]),2)) for i in o]); return o
def out(kind,s,sc,q,st,step=3,yf=None,gz=()):
    n=len(q); st=sorted({*st,*gz}); ks=sorted(set(range(0,n,step))|set(st)); y=HH(q[:,0],q[:,1]) if yf is None else yf; pts=[[round(float(q[i,0]),2),round(float(y[i]),2),round(float(q[i,1]),2)] for i in ks]; return dict(k=kind,s=round(float(sc),2),p=pts,at=[ks.index(i) for i in st],**(dict(g=[ks.index(i) for i in sorted(gz)]) if gz else {}))
A=[]; IN=(-99,99,-99,99)
de,fa,rb,sq=[(xyz(P[k]),P[k]['p'][:,3]/3000.) for k in('deer','fawn','rabbit','squir')]
for q,s in zip(*de):
    E=q[0]>0; box=(23.35,27.6,-9.2,3.) if E else (-29.5,-23.6,-6.5,2.6); r,st=walk(q[0],q[2],5.2,.20,box,.62,6,lambda u,v:.35*np.abs(np.abs(u)-23.6)); A.append(out('deer',s,1,r,st,gz=graze(r,21. if E else -23.)) | {'s':round(float(s),2)})
for q,s in zip(*fa):
    if q[0]<30: A.append(dict(k='fawn',s=round(float(s),2),lead=0,p=[],at=[])); continue
    r,st=walk(q[0],q[2],4.6,.18,(45.6,51.,69.6,75.),.62,5,lambda u,v:.25*np.abs(u-46)); A.append(out('fawn',s,s,r,st,gz=graze(r,45.,.6)))
for q,s in zip(*rb): r,st=walk(q[0],q[2],2.6,.12,IN,.62,6); A.append(out('rabbit',s,s,r,st))
for q,s in zip(*sq):   # 松鼠：在树桩上坐着，跳下来在旁边转一圈，再跳回去
    X,Z,y,d,ok=region(q[0],q[2],2.1,.10,IN,.7); L,_=label(ok,np.ones((3,3))); k=1+int(np.argmax([(L==i).sum() for i in range(1,L.max()+1)])); r,st=walk(*[float(v[L==k][np.hypot(X[L==k]-q[0],Z[L==k]-q[2]).argmin()]) for v in(X,Z)],1.9,.10,IN,.7,4)
    top=np.array([[q[0],q[2]]]); y=np.r_[q[1],HH(r[:,0],r[:,1])]; A.append(out('squir',s,s,np.concatenate([top,r]),[0]+[i+1 for i in st],3,y))
import json; f=G+'/src/level/ch2_animal_paths.ts'
open(f,'w').write('// 由 tools/envart/ch2/animals.py 生成，别手改。k 种类，s 大小，p 一圈路上的点 [x, 高, z]，at 在哪几个点停下来，g 其中哪几处低头吃草（没写就随意），lead 跟着第几只走\nexport type Walk = { k: \'deer\' | \'fawn\' | \'rabbit\' | \'squir\'; s: number; p: [number, number, number][]; at: number[]; g?: number[]; lead?: number };\nexport const WALKS: Walk[] = '+json.dumps(A,separators=(',',':'))+';\n')
for a in A: p=np.array(a['p']); print(a['k'],a['s'],len(p),'%.1f 米'%np.hypot(*np.diff(p[:,[0,2]],axis=0).T).sum() if len(p) else '跟着妈妈',len(a['at']),p[0].tolist() if len(p) else '')
print(os.path.getsize(f)//1024,'KB')
