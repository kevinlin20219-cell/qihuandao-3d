#!/usr/bin/env python3
"""换石头以后，把旧石头的碰撞从 col.wasm 里拿掉（不拿掉的话，新石头比旧石头瘦，周围会有一圈看不见的墙）。
旧碰撞固定从 hero1.py 的 BASE 那个提交里读，重复跑结果一样。新石头自己的碰撞由 ROCKS（src/level/ch1_rocks.ts）在游戏里补。
判断办法：把每一块独立的碰撞和看得见的石头、树、地形都画成 10 厘米一格的高度图；和新石头叠在一起、或者大半露在空气里的旧石头去掉；树根、荆棘、峡谷边的岩壁留着。
  python3 colrock.py [提交号]    去掉以后要跑 reach.py（范围、掉落）和 tests/playthrough.py"""
import sys,os,json,struct,subprocess,ctypes,numpy as np,cv2
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
H=os.path.dirname(os.path.abspath(__file__)); G=os.path.abspath(H+'/../../..'); sys.path.insert(0,H+'/../hero'); import try_ch1,heropack
E=G+'/site/models/ch1_env/'; X0,Z0,S,NX,NZ=-30.,-98.,.1,600,1380
PADS=[(-1.7,18.2),(1.7,18.2)]   # 石门前两块踏石盘的位置（chapter1.ts 的 gatePads）
FLAT=[(-12.6,-10.2,-79.,-71.9),(10.8,12.4,-80.2,-72.),(-15.3,-14.2,-42.,-37.4),(11.4,16.2,-51.6,-47.5)]   # x0,x1,z0,z1
so='/tmp/colrock.so'; subprocess.run(['gcc','-O3','-shared','-fPIC',H+'/colrock.c','-o',so,'-lm'],check=True); L=ctypes.CDLL(so); P=ctypes.c_void_p
new=lambda:(np.full((NZ,NX),-99,'<f4'),np.full((NZ,NX),99,'<f4'))
def ras(V,I,t,b): V=np.ascontiguousarray(V,'<f4'); I=np.ascontiguousarray(I,'<u4'); L.ras(V.ctypes.data_as(P),I.ctypes.data_as(P),I.size//3,*map(ctypes.c_float,(X0,Z0,S)),NX,NZ,ctypes.c_float(1e9),t.ctypes.data_as(P),b.ctypes.data_as(P))
def rdcol(b):
    n=struct.unpack('<I',b[:4])[0]; J=json.loads(b[4:4+n]); o=4+n
    def pl(o,n): a=np.frombuffer(b,np.uint8,n*4,o).reshape(4,n).astype(np.uint32); z=a[0]|a[1]<<8|a[2]<<16|a[3]<<24; return (z>>1).astype(np.int64)*np.where(z&1,-1,1)-(z&1)
    return np.cumsum(pl(o,J['nv']*3).reshape(3,-1),1).T,np.cumsum(pl(o+J['nv']*12,J['nt']*3)).reshape(-1,3),J['cyl']
def wrcol(f,V,F,cyl):   # 和 colpack.py 同一种写法：差分、分字节，压缩后小
    u,i=np.unique(F.ravel(),return_index=True); order=F.ravel()[np.sort(i)]; o=np.full(len(V),-1); o[order]=np.arange(len(order)); V=V[order].astype(np.int32); F=o[F]
    zz=lambda a:((a<<1)^(a>>31)).astype(np.uint32); planes=lambda a:np.frombuffer(a.astype('<u4').tobytes(),np.uint8).reshape(-1,4).T.tobytes()
    j=json.dumps(dict(nv=len(V),nt=len(F),cyl=cyl)).encode(); j+=b' '*(-len(j)%4); b=struct.pack('<I',len(j))+j+planes(zz(np.diff(V,axis=0,prepend=np.zeros((1,3),np.int32)).astype(np.int32).T.ravel()))+planes(zz(np.diff(F.ravel(),prepend=0).astype(np.int32))); open(f,'wb').write(b); return len(b)
def place(k,v,m):
    x,y,z=try_ch1.xyz(v[None])[0]; s=v['p'][3]/3000; a=v['y']/255*2*np.pi; p=m['p']*s; c,q=np.cos(a),np.sin(a); return np.c_[p[:,0]*c+p[:,2]*q+x,p[:,1]+y,-p[:,0]*q+p[:,2]*c+z]
def views():
    """看得见的东西：地形、新石头、树干（填实）、灌木倒木"""
    M={**heropack.read(E+'models.wasm'),**heropack.read(E+'common.wasm')}; PL=try_ch1.rd(open(E+'place.wasm','rb').read()); hero,trunk,soft=new()[0],new()[0],new()[0]; d=new()[1]
    TR={'oak':'treeA','young':'treeD','elder':'treeC','broad':'treeA_b','birch':'birch','pine':'pine','cherry':'cherry','willow':'willow'}; SO=('bushA','bushB','bramble','hydr','berry','tfern','hosta','arch','stump','mlog','rootA')
    for k in PL:
        for v in PL[k]:
            x,y,z=try_ch1.xyz(v[None])[0]
            if not(-38<x<38 and -106<z<48): continue
            if k.startswith(('rock','peb','step','wall','talus')): ras(place(k,v,M[k]),M[k]['i'],hero,d)
            elif k in SO: ras(place(k,v,M[k]),M[k]['i'],soft,d)
            elif k in TR:
                m=M[TR[k]]; W=place(k,v,m); I=m['i']; I=I[W[I][:,:,1].max(1)<y+1.8]; t=new()[0]; ras(W,I,t,d); c=(t>y-.3).astype(np.uint8); i,j=int((x-X0)/S),int((z-Z0)/S)
                cs,_=cv2.findContours(cv2.morphologyEx(c,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); core=np.zeros_like(c); r=int((.95 if k=='elder' else .5)*v['p'][3]/3000/S)+1; cv2.drawContours(core,cs,-1,1,-1); disk=np.zeros_like(c); cv2.circle(disk,(i,j),r,1,-1); np.maximum(trunk,t,out=trunk); trunk[(core&disk)>0]=y+9
    return hero,trunk,soft
def terrain():
    """看得见的地面，画成高度图"""
    b=open(E+'terrain.wasm','rb').read(); a,c,d=struct.unpack('<3I',b[:12]); J=json.loads(b[12:12+a]); V=np.frombuffer(b,'<f4',c//4,12+a).reshape(-1,3); I=np.frombuffer(b,'<u2',d//2,12+a+c); t,o=new()
    for vo,vn,io,n in J['chunks']: ras(V[vo:vo+vn],I[io:io+n].astype(np.uint32),t,o)
    return t
def sectors(k,v,m,g):
    """一块石头：12 个方向上底边离地多高（最高的那个方向）、露出地面多高"""
    x,y,z=try_ch1.xyz(v[None])[0]; t,b=new(); ras(place(k,v,m),m['i'],t,b); jj,ii=np.nonzero((t>-90)&(g>-90))
    if len(jj)<4: return 0.,0.
    an=((np.arctan2(Z0+(jj+.5)*S-z,X0+(ii+.5)*S-x)+np.pi)/(2*np.pi)*12).astype(int)%12; q=(b-g)[jj,ii]; m=(t>-90)&(g>-90); e=m&~cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool); under=min(.16,max(0.,float(np.median((b-g)[e]))))   # 底边往里收的石头，外圈一半以上离地：再压一点
    return max(max(q[an==a].min() for a in range(12) if (an==a).any()),under if k.startswith('rock') else 0),float((t-g)[jj,ii].max())
def settle():
    """架在斜坡上、底边悬着的石头往土里坐一坐；坐下去还悬着的小石子拿掉"""
    M={**heropack.read(E+'models.wasm'),**heropack.read(E+'common.wasm')}; f=E+'place.wasm'; P=try_ch1.rd(open(f,'rb').read()); g=terrain(); n=d=0
    for k in P:
        if not k.startswith(('rockB','rockC','rockD','rockG','rockE','rockF','peb','step')): continue
        q=try_ch1.xyz(P[k]); keep=np.ones(len(q),bool)
        for i,(x,y,z) in enumerate(q):
            if not(-29<x<29 and -97<z<39) or -70.5<z<-50.5: continue
            gap,h=sectors(k,P[k][i],M[k],g)
            if gap<.03: continue
            dy=min(gap+.03,(.22 if h>1.6 else .45)*max(h,0)); P[k]['p'][i,1]-=round(dy*128); n+=1
            if not k.startswith('rock') and gap-dy>.07: keep[i]=False; d+=1
        P[k]=P[k][keep]
    try_ch1.wr(f,P); print('石头往下坐',n,'块，其中拿掉悬空的小石子',d,'块')
def poke():
    """石头里头长出来的草：根在石头底下，只有叶尖戳出石面，远看像一片黑碎点。散石头要四周 25 厘米都盖住才去掉，石脚边那圈遮接缝的草不动；崖壁顶上没有石脚，根被盖住就去掉"""
    hero=views()[0]; f=E+'place.wasm'; P=try_ch1.rd(open(f,'rb').read()); r=int(.25/S); K=cv2.erode(np.where(hero>-90,hero,-99).astype(np.float32),np.ones((2*r+1,2*r+1),np.uint8)); n={}
    M=heropack.read(E+'common.wasm'); M={**heropack.read(E+'models.wasm'),**M}; W,dn=new()
    for k in P:
        if k.startswith(('wall','talus')):
            for v in P[k]: ras(place(k,v,M[k]),M[k]['i'],W,dn)
    K=np.maximum(K,W)
    for k in('grass','grassT','clov','fern'):
        if k not in P: continue
        q=try_ch1.xyz(P[k]); i=((q[:,0]-X0)/S).astype(int); j=((q[:,2]-Z0)/S).astype(int); ok=(i>=0)&(j>=0)&(i<K.shape[1])&(j<K.shape[0]); d=np.full(len(q),-1.); d[ok]=K[j[ok],i[ok]]-q[ok,1]; m=(d>.06)&(d<1.2)
        n[k]=int(m.sum()); P[k]=P[k][~m]
    try_ch1.wr(f,P); print('去掉长在石头里的草',n)
def chip():
    """主石 A 模型右下角外面自带一小片碎石，只高 11 厘米、半埋在草里，露出来像一个小尖角：去掉（近模、远模一起，碰撞用远模算）"""
    f=E+'common.wasm'; M=heropack.read(f)
    for k in('rockA','rockA_f'):
        m=M[k]; p=m['p'].astype(float); c=p[m['i']]; bad=((c[:,:,0]>2.70)&(c[:,:,0]<3.30)&(c[:,:,2]>1.28)&(c[:,:,2]<1.95)&(c[:,:,1]<.14)).all(1); i=m['i'][~bad]; u,n=np.unique(i,return_inverse=True); M[k]=dict({q:m[q][u] for q in m if q!='i'},i=n.reshape(-1,3).astype(m['i'].dtype)); print(k,'去掉碎石片',int(bad.sum()),'面')
    heropack.write(f,M)
def skirt():
    """主石 A 右下的石脚：底边和草地交成一条直线，沿着外沿种一圈草、几丛蕨"""
    f=E+'place.wasm'; P=try_ch1.rd(open(f,'rb').read()); M=heropack.read(E+'common.wasm'); g=terrain(); t,b=new(); v=P['rockA'][np.hypot(*(try_ch1.xyz(P['rockA'])[:,[0,2]]-[-5.70,-14.20]).T)<.2][0]; ras(place('rockA',v,M['rockA']),M['rockA']['i'],t,b)
    m=((t>g+.03)&(g>-90)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); e=cv2.dilate(m,np.ones((3,3),np.uint8))&~m; jj,ii=np.nonzero(e); x=X0+(ii+.5)*S; z=Z0+(jj+.5)*S; s=(x>-4.9)&(x<-2.1)&(z>-15.0)&(z<-10.9); q=np.c_[x,g[jj,ii],z][s]
    r=np.random.default_rng(1228); r.shuffle(q); n={}
    for k,gap,a,b_ in(('fern',.62,.50,.72),('grass',.12,.62,1.0),('grassT',.42,.45,.7)):
        L=[]
        for w in q:
            if all((w[0]-o[0])**2+(w[2]-o[2])**2>gap*gap for o in L): L.append(w)
        V=np.repeat(P[k][:1],len(L),0); V['y']=r.integers(0,256,len(L))
        for i,w in enumerate(L): V['p'][i]=[round((w[0]+r.normal(0,.03))*128)+32768,round((w[1]-.03)*128)+32768,round((w[2]+r.normal(0,.03))*128)+32768,round(r.uniform(a,b_)*3000)]
        P[k]=np.concatenate([P[k],V]); n[k]=len(L)
    try_ch1.wr(f,P); print('主石 A 石脚补种',n)
def collar():
    """走得到的大石头、石门前两块踏石盘：石脚外沿一圈草和几丛蕨，压住底边（只有外观）。踏石盘在土路上，草长不高，用三叶草和小石子"""
    f=E+'place.wasm'; P=try_ch1.rd(open(f,'rb').read()); M=heropack.read(E+'common.wasm'); g=terrain(); r=np.random.default_rng(1229); add={'grass':[],'grassT':[],'fern':[]}
    for k in[k for k in P if k.startswith('rock')]:
        for v,(x0,y0,z0) in zip(P[k],try_ch1.xyz(P[k])):
            if v['p'][3]/3000<.8 or not(abs(x0)<29 and -97<z0<37) or -70.5<z0<-50.5: continue
            t,b=new(); ras(place(k,v,M[k]),M[k]['i'],t,b); m=((t>g+.05)&(b<g+.5)&(g>-90)).astype(np.uint8); e=cv2.dilate(m,np.ones((3,3),np.uint8))&~m; jj,ii=np.nonzero(e); q=np.c_[X0+(ii+.5)*S,g[jj,ii],Z0+(jj+.5)*S]; r.shuffle(q)
            for a,gap,s0,s1 in(('fern',1.5,.42,.62),('grass',.20,.50,.85),('grassT',.75,.38,.58)):
                L=[]
                for w in q:
                    if w[1]<-1 or not all((w[0]-o[0])**2+(w[2]-o[2])**2>gap*gap for o in L): continue
                    L.append(w); add[a].append((w[0],w[1]-.03,w[2],r.uniform(s0,s1)))
    for x0,z0 in PADS:
        for k in range(24): a=k*.2618+r.normal(0,.08); d=r.uniform(.90,.98); x,z=x0+np.cos(a)*d,z0+np.sin(a)*d; t_=('clov','pebA','pebB','clov','pebC')[int(r.integers(5))]; add.setdefault(t_,[]).append((x,g[int((z-Z0)/S),int((x-X0)/S)]-.02,z,r.uniform(.45,.75) if t_=='clov' else r.uniform(.13,.24)))
    for a,L in add.items(): V=np.repeat(P[a][:1],len(L),0); V['y']=r.integers(0,256,len(L)); V['p']=[[round(x*128)+32768,round(y*128)+32768,round(z*128)+32768,round(s_*3000)] for x,y,z,s_ in L]; P[a]=np.concatenate([P[a],V])
    try_ch1.wr(f,P); print('石脚补种',{k:len(v) for k,v in add.items()})
def bank():
    """坡路两边那两道直坎（x ±7.9，z -37 到 -17，高一米多）：坎脚一排蕨、矮灌木，坎沿垂几丛蕨，中间露出石头（只有外观）"""
    f=E+'place.wasm'; P=try_ch1.rd(open(f,'rb').read()); g=terrain(); r=np.random.default_rng(2051); hy=try_ch1.xyz(P['hydr']); add={'fern':[],'bushB':[],'grassT':[]}
    H=lambda x,z:g[int((z-Z0)/S),int((x-X0)/S)]
    for sd in(-1,1):
        z=-37.
        while z<-16.8:
            z+=r.uniform(.34,.62); k=next((i for i in range(30) if H(sd*(8.7-i*.1),z)-H(sd*(8.5-i*.1),z)>.45),None)
            if k is None: continue
            x=8.45-k*.1; near=np.hypot(hy[:,0]-sd*x,hy[:,2]-z).min(); q=r.random()
            if q<.60: xx=sd*(x-r.uniform(.12,.40)); add['fern'].append((xx,H(xx,z)-.05,z,r.uniform(.55,.95)))
            elif near>1.: xx=sd*(x-r.uniform(.05,.25)); add['bushB'].append((xx,H(xx,z)-.12,z,r.uniform(.42,.68)))
            if r.random()<.45: xx=sd*(x+.42); add['fern'].append((xx,H(xx,z)-.06,z,r.uniform(.45,.75)))
            for _ in range(3): zz=z+r.uniform(-.3,.3); xx=sd*(x-r.uniform(.05,.3)); add['grassT'].append((xx,H(xx,zz)-.03,zz,r.uniform(.5,.9)))
    for a,L in add.items(): V=np.repeat(P[a][:1],len(L),0); V['y']=r.integers(0,256,len(L)); V['p']=[[round(x*128)+32768,round(y*128)+32768,round(z*128)+32768,round(s_*3000)] for x,y,z,s_ in L]; P[a]=np.concatenate([P[a],V])
    try_ch1.wr(f,P); print('直坎补种',{k:len(v) for k,v in add.items()})
def hydrclear():
    """绣球花让开灌木：最多挪 1 米，挪到周围最空的草地上；还压在花上的蕨和矮灌木拿掉。不上路、不进石头和树干（只有外观）"""
    f=E+'place.wasm'; P=try_ch1.rd(open(f,'rb').read()); g=terrain(); hero,trunk,_=views(); xz=lambda k:try_ch1.xyz(P[k])[:,[0,2]]; sc=lambda k:P[k]['p'][:,3]/3000.
    OB=[(k,w) for k,w in(('bushA',.62),('bushB',.50),('berry',.70),('bramble',.70),('fern',.42),('hosta',.30),('mlog',1.15)) if k in P]; O=np.concatenate([np.c_[xz(k),sc(k)*w] for k,w in OB]); gr=np.concatenate([xz(k) for k in('grass','grass_b','grassT') if k in P]); hy=P['hydr']; pos=try_ch1.xyz(hy).copy(); mv=[]
    ij=lambda x,z:(int((z-Z0)/S),int((x-X0)/S))
    for n,(x,y,z) in enumerate(pos):
        if not(X0+2<x<-X0-2): continue
        R=.55*sc('hydr')[n]; g0=g[ij(x,z)]; best=None
        for d in(0,.2,.4,.6,.8,1.):
            for a in np.arange(16 if d else 1)*.3927:
                X,Z=x+np.cos(a)*d,z+np.sin(a)*d; j,i=ij(X,Z); w=slice(j-3,j+4),slice(i-3,i+4)
                if d and(abs(g[j,i]-g0)>.18 or np.ptp(g[w])>.35 or (hero[w]>g[w]+.10).any() or (trunk[w]>g[w]+.3).any() or (np.hypot(gr[:,0]-X,gr[:,1]-Z)<.6).sum()<4 or np.hypot(np.delete(pos[:,0],n)-X,np.delete(pos[:,2],n)-Z).min()<1.): continue
                c=np.clip(O[:,2]+R-np.hypot(O[:,0]-X,O[:,1]-Z),0,None).sum()+.12*d
                if best is None or c<best[0]-1e-6: best=(c,X,Z,d,g[j,i]-g0)
        c,X,Z,d,dy=best; pos[n]=X,y+dy,Z; mv.append(d); hy['p'][n][:3]=[round((q+256)*128) for q in pos[n]]
    cut={}
    for k,w in(('fern',.36),('bushB',.40),('hosta',.25),('grassT',.10),('lupin',.22),('foxg',.22),('goldr',.22),('flW',.06),('flP',.06),('flB',.06),('flO',.06),('flY',.06)):
        if k not in P: continue
        q=xz(k); d=np.hypot(q[:,None,0]-pos[None,:,0],q[:,None,1]-pos[None,:,2])-.42*sc('hydr')[None]; b=(d<w*sc(k)[:,None]).any(1); cut[k]=int(b.sum()); P[k]=P[k][~b]
    try_ch1.wr(f,P); print('绣球花挪开',sum(d>0 for d in mv),'丛；拿掉',cut)
def main(base,write=True):
    V,F,cyl=rdcol(subprocess.check_output(['git','-C',G,'show',base+':site/models/ch1_env/col.wasm'])); V8=V/8192.
    _,w=np.unique(V,axis=0,return_inverse=True); q=w.ravel()[F]; n,l=cc(coo_matrix((np.ones(len(q)*2),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,2]])),(w.max()+1,)*2),False); lt=l[q[:,0]]
    order=np.argsort(lt); sp=np.split(order,np.cumsum(np.bincount(lt,minlength=n))[:-1]); lo=np.array([V8[F[s]].reshape(-1,3).min(0) for s in sp]); hi=np.array([V8[F[s]].reshape(-1,3).max(0) for s in sp]); wide=(hi-lo)[:,[0,2]].max(1); big=wide>9
    g=terrain(); hero,trunk,soft=views(); vis=np.maximum(np.maximum(g,hero),np.maximum(trunk,soft)); gone=np.zeros(n,bool); rep=[]
    for c in range(n):
        if big[c] or hi[c,0]<X0 or lo[c,0]>-X0 or (hi[c,1]-max(lo[c,1],-1)>5.8 and not -49.9>(lo[c,2]+hi[c,2])/2>-52.5 and wide[c]<5): continue
        t,b=new(); ras(V8[F[sp[c]]].reshape(-1,3),np.arange(len(sp[c])*3),t,b); m=(t>g+.12)&(g>-90)
        if m.sum()<3: continue
        h=float((t-g)[m].max()); hc=((hero>g+.1)&m).sum()/m.sum(); tc=((trunk>g+.05)&m).sum()/m.sum(); inv=(t-vis>.25)[m].mean(); cz=(lo[c,2]+hi[c,2])/2; edge=(-52.5<cz<-49.9) or (-72.6<cz<-70)
        if h>.3 and tc<(.35 if hc>.4 and wide[c]>4 else .15) and (inv>.55 and hc>.2 if edge else hc>.2 and inv>.12 or inv>.5): gone[c]=True; rep.append((round(h,2),round(float((lo[c,0]+hi[c,0])/2),1),round(cz,1),round(float(hc),2),round(float(inv),2)))
    # 上面按格子数挑，太碎的渣会漏掉：落在已经去掉的大石头范围里的小碎块，一起去掉
    G_=np.flatnonzero(gone&(wide>1.2)); mid=(lo+hi)/2; crumb=0
    for c in np.flatnonzero(~gone&(wide<1.2)):
        x,y,z=mid[c]; i,j=int((x-X0)/S),int((z-Z0)/S)
        if 0<=i<NX and 0<=j<NZ and y>g[j,i]+.08 and trunk[j,i]<g[j,i]+.5 and ((lo[G_,0]-.2<x)&(hi[G_,0]+.2>x)&(lo[G_,2]-.2<z)&(hi[G_,2]+.2>z)&(hi[G_,1]+.2>y)).any(): gone[c]=True; crumb+=1
    print('碎渣',crumb)
    # 换了地形以后，几条旧的土埂还留在碰撞里，看着是平的草地：压到看得见的地面上
    u=np.unique(F[~gone[lt]]); x,y,z=V8[u].T; low=np.zeros(len(u),bool)
    for a,b_,c,d in FLAT: low|=(x>a)&(x<b_)&(z>c)&(z<d)
    from scipy.ndimage import map_coordinates; gy=map_coordinates(g,[(z-Z0)/S-.5,(x-X0)/S-.5],order=1,mode='nearest'); gy=np.maximum(gy,1.1); low&=(y>gy+.12); V=V.copy(); V[u[low],1]=np.round(gy[low]*8192).astype(V.dtype); print('压平土埂的点',int(low.sum()))
    kc=[]; dc=[]
    for a in cyl:
        i,j=int((a[0]-X0)/S),int((a[2]-Z0)/S); bad=a[3]>.3 and 0<=i<NX and 0<=j<NZ and hero[j,i]>g[j,i]+.2 and trunk[j,i]<g[j,i]+.5 and not(-52.5<a[2]<-49.9 or -72.6<a[2]<-70); bad|=a[3]>.6 and any(q[0]<a[0]<q[1] and q[2]<a[2]<q[3] for q in FLAT) and trunk[j,i]<g[j,i]+.5; (dc if bad else kc).append(a)
    K=~gone[lt]; print('旧石头碰撞去掉',int(gone.sum()),'块、',int((~K).sum()),'个三角；圆柱去掉',len(dc),[(round(a[0],1),round(a[2],1),round(a[3],2)) for a in dc])
    if write: print('col.wasm',wrcol(E+'col.wasm',V,F[K],kc)//1024,'KB')
if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else 'c097719')
