"""天空树（重做）：约 900 米高、树冠 1200 多米宽的老树。枝条用"空间争抢"法长出来：先摆好一团团树冠，枝条自己伸过去"""
from skyparts import *
from scipy.spatial import cKDTree
def grow(seed=4,H=880.,W=690.):
    """返回 枝条链 [(点列,粗细)]、叶团点、叶团大小（单位：米，树根在原点）"""
    g=np.random.default_rng(seed); L=[]
    # 树冠的团：外圈低、中间高的伞形，几层叠着
    for ring,(n,rr,zz,sz) in enumerate(((15,.88,.535,.158),(11,.66,.70,.180),(8,.40,.845,.180),(4,.14,.965,.165),(6,.44,.53,.120))):
        for k in range(n):
            a=(k+.5*(ring%2)+g.uniform(-.22,.22))*6.283/n; r=W*rr*g.uniform(.84,1.13); L.append((r*math.cos(a),r*math.sin(a)*.85,H*(zz+g.uniform(-.055,.055)),W*sz*g.uniform(.72,1.32)))
    L=np.array(L); 
    def inside(n,q0,q1): # 团里的点：上鼓下平
        i=g.choice(len(L),n,p=L[:,3]**2/(L[:,3]**2).sum()); d=unit(g.normal(0,1,(n,3))); d[:,2]=np.where(d[:,2]<0,d[:,2]*.30,d[:,2]*.78); q=g.uniform(q0**3,q1**3,n)**(1/3); nz=1+.75*(fbm(d[:,0]*1.7+i*3.1,d[:,1]*1.7+d[:,2]*2.3+i,3)-.5)*2; return L[i,:3]+d*(L[i,3]*q*nz)[:,None]
    A=inside(3000,.15,.92); N=[np.array((0,0,0.))]; par=[-1]; m=26
    for k in range(1,m): u=k/m; N.append(np.array((26*math.sin(u*2.6),-14*math.sin(u*3.3+.4),u*H*.40))); par.append(k-1)
    st=15.
    for it in range(140):
        T=cKDTree(np.array(N)); d,i=T.query(A,distance_upper_bound=520.); ok=np.isfinite(d); A=A[~(ok&(d<30))]
        if len(A)<25: break
        d,i=cKDTree(np.array(N)[8:]).query(A); i=i+8; new=0; Nn=np.array(N); D=np.zeros_like(Nn); c=np.zeros(len(Nn)); np.add.at(D,i,unit(A-Nn[i])); np.add.at(c,i,1)
        for j in np.where(c>0)[0]:
            dr=unit(D[j]/c[j]+g.normal(0,.16,3)+np.array((0,0,.05))+(.55*unit(Nn[j]-Nn[par[j]]) if par[j]>=0 else 0)); q=Nn[j]+dr*st
            if T.query(q)[0]>st*.45: N.append(q); par.append(int(j)); new+=1
        if not new: break
    N=np.array(N); n=len(N); ch=[[] for _ in range(n)]; 
    for k in range(1,n): ch[par[k]].append(k)
    R=np.zeros(n); e=2.1
    for k in range(n-1,-1,-1): R[k]=max(1.,sum(R[c]**e for c in ch[k])**(1/e)) if ch[k] else 1.
    R=1.0+60*(R/R[0])**1.15; C=[]; stack=[(0,-1)]
    while stack:
        k,p=stack.pop(); P=[k] if p<0 else [p,k]
        while ch[k]: o=sorted(ch[k],key=lambda c:-R[c]); stack+=[(c,k) for c in o[1:]]; k=o[0]; P.append(k)
        q=N[P].copy(); r=R[P].copy()
        if p>=0: r[0]=min(r[0],r[1]*1.25)
        for _ in range(2): q[1:-1]=.25*q[:-2]+.5*q[1:-1]+.25*q[2:]; r[1:-1]=.25*r[:-2]+.5*r[1:-1]+.25*r[2:]
        C.append((q,r))
    F=inside(36000,.55,1.0); s=g.uniform(.40,.85,len(F)); tip=np.concatenate([q[-3:] for q,r in C if r[-1]<4.5]); F=np.concatenate([F,tip+g.normal(0,7,tip.shape)]); s=np.concatenate([s,g.uniform(.45,.85,len(tip))]); return C,F,s,N,R
def build(TP,bark,leaves,seed=4,H=880.,W=690.):
    g=np.random.default_rng(seed+50); C,F,s,N,R=grow(seed,H,W); mb=MB(); print('天空树 枝',len(C),'叶团',len(F))
    for q,r in C:
        n=len(q); big=r[0]>9
        if big: # 粗枝加一点扭劲
            q=q+np.cumsum(g.normal(0,.5,q.shape),0)*np.linspace(0,1,n)[:,None]
        if r[0]>30: r=r*(1+.55*np.exp(-np.arange(n)/3.6)); 
        tube(mb,q,r,72 if r[0]>30 else 18 if big else 7 if r[0]>3 else 5,bumps=.13 if r[0]>30 else .07 if big else 0)
    for k in range(22): # 板根：从树身鼓出来，往四周扎进云海
        a=k*6.283/22+g.normal(0,.10); d=np.array((math.cos(a),math.sin(a),0)); t=np.linspace(0,1,26)[:,None]; r=g.uniform(170,430); q=d*(30+r*t**1.3)+np.array((0,0,1.))*(g.uniform(110,330)*(1-t)**3.2-g.uniform(150,230)*t**1.4+6)+np.cumsum(g.normal(0,1.5,(26,3)),0)*t; tube(mb,q,(5+21*np.sin(np.linspace(.10,1,26)*2.7)**.8)*g.uniform(.7,1.15),16,bumps=.2)
        for j in range(3): i=g.integers(9,20); u=np.linspace(0,1,12)[:,None]; tube(mb,q[i]+(d*g.uniform(20,80)+g.normal(0,28,3)*np.array((1,1,0))+np.array((0,0,-g.uniform(70,150))))*u**1.1,np.linspace(6,1.2,12),8)
    ax=C[0][0]; rr=C[0][1] # 贴着树身往上爬的粗筋（老树的绞纹）
    for k in range(26):
        a0=g.uniform(0,6.283); tw=g.uniform(.25,.8); n=g.integers(12,24); i=np.arange(min(n,len(ax)-1)); a=a0+tw*i/len(i)*2; R0=rr[i]*(1+.45*np.exp(-i/3.6))*.93; q=ax[i]+np.stack([np.cos(a)*R0,np.sin(a)*R0,0*a],1); tube(mb,q,np.linspace(13,3,len(i))*g.uniform(.6,1.2),10,bumps=.12)
    big=np.where((R>5)&(R<17)&(N[:,2]>H*.40))[0]
    for k in g.choice(big,min(70,len(big)),False): # 从粗枝垂下来的气根
        p=N[k]; Lh=g.uniform(70,230); u=np.linspace(0,1,12)[:,None]; tube(mb,p+np.array((g.normal(0,8),g.normal(0,8),-Lh))*u+np.cumsum(g.normal(0,.9,(12,3)),0)*u,np.linspace(1.7,.5,12),5)
    o=mb.obj('天空树',[bark]); o.location=TP; return F+TP,s
def birds(n,c,r,seed=2):
    """一群鸟（只当比例尺）：两片翅膀"""
    g=np.random.default_rng(seed); V=[];T=[]
    for k in range(n):
        p=np.array(c)+g.normal(0,1,3)*np.array(r); a=g.normal(-.5,.25); f=np.array((math.cos(a),math.sin(a),.05)); s=np.array((-f[1],f[0],0)); L=g.uniform(5,8); h=g.uniform(-.25,.7); i=len(V); V+=[p+f*L*.45,p-f*L*.35,p+s*L+np.array((0,0,h*L))-f*L*.15,p-s*L+np.array((0,0,h*L))-f*L*.15]; T+=[(i,i+1,i+2),(i,i+1,i+3)]
    return mesh('鸟群',np.array(V),np.array(T),emis('鸟',(1.,.95,.88),.9))
