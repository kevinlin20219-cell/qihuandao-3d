"""近看的石头削成一块块平面，棱是硬的。通用精修的 B–F 模型是圆滚滚的，光靠贴图画不出棱（用户 12-29 16:56）。
只改本章包里近看的那一份；远看的那份（_f）不动，碰撞照它算，所以碰撞不变。每个点最多挪 LIM 米。"""
import numpy as np
def chisel(m,k=26,seed=7,LIM=.085,it=40):
    p=np.array(m['p'],float); i=np.array(m['i'],int); w,inv=np.unique(np.round(p,4),axis=0,return_inverse=True); inv=inv.ravel(); f=inv[i]; f0=f
    n=np.cross(w[f[:,1]]-w[f[:,0]],w[f[:,2]]-w[f[:,0]]); a=np.linalg.norm(n,axis=1); n/=np.maximum(a,1e-12)[:,None]; c=w[f].mean(1); L=float((w.max(0)-w.min(0)).max())
    X=np.c_[n*.95,c/L*1.35]; r=np.random.default_rng(seed); S=[int(np.argmax(a))]; d=np.full(len(X),9.)
    for _ in range(k-1): d=np.minimum(d,((X-X[S[-1]])**2).sum(1)); q=d*a; S.append(int(r.choice(len(X),p=q/q.sum())))
    C=X[S].copy()
    for _ in range(it):
        g=((X[:,None]-C[None])**2).sum(2).argmin(1)
        for j in range(k):
            s=g==j
            if s.any(): C[j]=(X[s]*a[s,None]).sum(0)/a[s].sum(); C[j,:3]*=.95/max(np.linalg.norm(C[j,:3]),1e-9)
    N=np.zeros((k,3)); D=np.zeros(k)
    for j in range(k):
        s=g==j
        if s.any(): v=(n[s]*a[s,None]).sum(0); N[j]=v/np.linalg.norm(v); D[j]=((c[s]@N[j])*a[s]).sum()/a[s].sum()
    A=np.zeros((len(w),3,3)); B=np.zeros((len(w),3)); see=set()
    for t,j in zip(f,g):
        for v in t:
            if (v,j) in see: continue
            see.add((v,j)); A[v]+=np.outer(N[j],N[j]); B[v]+=N[j]*D[j]
    lam=.03; x=np.linalg.solve(A+np.eye(3)*lam,(B+w*lam)[...,None])[...,0]; e=x-w; l=np.linalg.norm(e,axis=1); x=w+e*np.minimum(1,LIM/np.maximum(l,1e-9))[:,None]
    o=dict(m); o['p']=x[inv].astype(m['p'].dtype); return o,float(l.mean()),float(np.minimum(l,LIM).max())
def run(path,keys,k=26):
    import heropack; M=heropack.read(path)
    for q in keys: M[q],b,c=chisel(M[q],k,seed=ord(q[-1])); print(q,'削成平面：平均挪 %.3f 米，最多 %.3f 米'%(b,c))
    heropack.write(path,M)
