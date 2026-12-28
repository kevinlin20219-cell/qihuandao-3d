#!/usr/bin/env python3
"""羽扇豆近看的模型 lupinN：一圈圈小花瓣，真有厚度；位置和高矮照旧模型 lupin 的每一根花穗。7.5 米以外还用旧的（ch1_world.ts 的 lod）。
由 hero1.py 接着跑；重复跑结果一样。"""
import os,sys,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../hero'); import heropack
F=H+'/../../../site/models/ch1_env/models.wasm'; M=heropack.read(F); o=M['lupin']; r=np.random.default_rng(41)
S=[]   # 旧模型：一根花穗 = 两张交叉的片，各 6 个点
for a in range(0,len(o['p'])-11,12):
    q=o['p'][a:a+12]; y=np.unique(q[:,1].round(3))
    if len(y)==3 and y[2]-y[0]>.2: S.append([q[np.isclose(q[:,1],v,atol=2e-3)].mean(0) for v in y])
P,N,U,C,I=[],[],[],[],[]
uv=lambda x,y:(round(x/2048*65535),round(y/2048*65535))   # 贴图上的一个点 = 一种颜色
G1,G2=uv(1648,2030),uv(1712,2030); DARK,MID,LITE,TIP=uv(86,1850),uv(60,1856),uv(150,1868),uv(1968,2030)
import PIL.Image as im; A=np.array(im.open(H+'/../../../site/models/ch1_env/leaf1.webp').convert('RGBA')); V=[(x,y,A[y,x,:3].astype(int)) for y in range(1810,2040,3) for x in range(16,246,3) if A[y,x,3]>250 and int(A[y,x,2])>int(A[y,x,1])+40]; L=np.array([v[2].sum() for v in V]); O=np.argsort(L)
DARK,MID,LITE=[uv(*V[O[int(len(O)*k)]][:2]) for k in(.02,.16,.42)]   # 紫星花瓣上最深、中间、最亮的三个点
def tri(ps,n,us,cs):
    b=sum(len(x) for x in P); P.append(np.array(ps)); N.append(np.tile(n,(len(ps),1))); U.append(np.array(us)); C.append(np.array(cs)); I.append(b+np.array([[0,k,k+1] for k in range(1,len(ps)-1)]))
for s,(b,m,t) in enumerate(S):
    h=t[1]-b[1]; rnd=int(60+r.random()*120); at=lambda k:(b*(1-k)*(1-2*k)+m*4*k*(1-k)+t*k*(2*k-1)); g=lambda k:int(38+217*k*k)   # G = 随风摆
    for k in range(3):   # 茎
        a=k*2.094; d=np.array([np.cos(a),0,np.sin(a)]); e=np.array([np.cos(a+2.094),0,np.sin(a+2.094)])
        for u0,u1 in((0,.45),(.45,.97)): tri([at(u0)+d*.009,at(u0)+e*.009,at(u1)+e*.004,at(u1)+d*.004],(d+e)/np.linalg.norm(d+e),[G2,G2,G1,G1],[(150,g(u),rnd,178) for u in(u0,u0,u1,u1)])
    for k in range(6):   # 贴着茎脚的掌状小叶
        a=k*1.047+r.random(); d=np.array([np.cos(a),0,np.sin(a)]); w=np.array([-d[2],0,d[0]]); c=at(.13); l=.085+.03*r.random()
        tri([c,c+d*l*.55+w*.018+[0,.030,0],c+d*l+[0,.012,0],c+d*l*.55-w*.018+[0,.030,0]],np.array([0,1.,0]),[G2,G1,G1,G1],[(170,g(.13),rnd,178)]*4)
    n=int(round((h*.70)/.040)); ph=r.random()*6
    for j in range(n):   # 一圈圈小花：下面大、开得满，顶上是小花苞
        k=.27+.72*j/(n-1); q=(k-.27)/.72; z=max(0.,1-q)**.55; R=.010+.030*z; ln=.016+.036*z; wd=.007+.016*z; c=at(k); m_=6 if q<.7 else 5 if q<.9 else 3
        for i in range(m_):
            a=ph+j*.52+i*6.283/m_+(r.random()-.5)*.25; d=np.array([np.cos(a),0,np.sin(a)]); w=np.array([-d[2],0,d[0]]); up=np.array([0,1.,0]); B=c+d*.004; ti=c+d*(R*.45+ln)-up*(.012*z-.010*q); mid=c+d*(R*.55+ln*.42)+up*.012
            sh=int(96+42*q+16*(r.random()-.5)); nn=d*.75+up*.65; nn/=np.linalg.norm(nn); lt=MID if (i+j)%3 else LITE
            for sg in(1,-1): tri([B,mid+up*.006,ti,B*.45+ti*.55+w*sg*wd-up*.008],(nn+w*sg*.55)/np.linalg.norm(nn+w*sg*.55),[DARK,lt,LITE if q<.8 else lt,MID if q<.6 else DARK],[(int(sh*.62),g(k),rnd,178),(sh,g(k),rnd,178),(min(255,sh+25),g(k),rnd,178),(int(sh*.85),g(k),rnd,178)])
z=lambda n:np.concatenate([np.clip(np.round(n*127),-127,127),np.zeros((len(n),1))],1)
M['lupinN']=dict(p=np.concatenate(P).astype('<f4'),n=z(np.concatenate(N)).astype('i1'),u=np.concatenate(U).astype('<u2'),c=np.concatenate(C).astype('u1'),i=np.concatenate(I).astype('<u2')); heropack.write(F,M); print('羽扇豆近模',len(S),'根花穗',len(M['lupinN']['i']),'面',len(M['lupinN']['p']),'点')
