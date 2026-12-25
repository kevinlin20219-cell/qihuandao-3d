import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from oudi_bird_a import *
first={}
for i,q in enumerate(wid): first.setdefault(q,i)
C=P[I].mean(1); cc=col[I].mean(1); g=(cc[:,1]>cc[:,2]*1.25)&(cc[:,1]>cc[:,0]*1.25); hair=cc.sum(1)<230
reg=(C[:,1]>.672)&(C[:,1]<.80)&(C[:,2]<-.066)&(C[:,2]>-.21)&(C[:,0]>-.05)&(C[:,0]<.13)
skin=(cc[:,2]>205)&(cc[:,1]>130)&(cc[:,1]<185)&(cc[:,0]>95)&(cc[:,0]<150)&(C[:,1]>.735)   # 脸和耳朵：保住
Wt=wid[I]; rem=tri.copy()
for it in range(7):
    m=np.zeros(wid.max()+1,bool); m[Wt[rem].ravel()]=1; rem|=reg&~g&~hair&~(skin&(C[:,2]>-.10))&m[Wt].any(1)
# 去掉孤立的小碎片
K=I[~rem]; f=np.arange(wid.max()+1)
def find(a):
    while f[a]!=a: f[a]=f[f[a]]; a=f[a]
    return a
for t in wid[K]: a,b_,c=map(find,t); f[a]=b_; f[find(c)]=find(b_)
r=np.array([find(q) for q in wid[K][:,0]]); u,n_=np.unique(r,return_counts=True); K=K[r==u[n_.argmax()]]
base={tuple(sorted(l)) for l in loops(I)}; gi=np.where(green&(P[:,1]>.6)&(P[:,1]<.7)&(np.abs(P[:,2])>.13))[0]; uvg=UV[gi[np.argsort(np.abs(col[gi]-np.median(col[gi],0)).sum(1))[0]]]
NV={k:[] for k in A}; NT=[]; b0=len(P)
for l in loops(K):
    if tuple(sorted(l)) in base or len(l)<3: continue
    ids=[first[q] for q in l]; X=P[ids]; print('loop',len(l),X.min(0).round(3),X.max(0).round(3)); nm=A['NORMAL'][ids].mean(0); nm/=np.linalg.norm(nm)+1e-9
    # 逐步向内收：两圈，再到中心
    c=X.mean(0); rows=[]; 
    for s in(0,.45,.8):
        Y=X+(c-X)*s
        if s: Y=(Y+np.roll(Y,1,0)+np.roll(Y,-1,0))/3
        rows.append(len(NV['POSITION'])+b0)
        for q,i in enumerate(ids):
            for k in A: NV[k].append(A[k][i].copy())
            NV['POSITION'][-1]=Y[q].astype('f4'); NV['TEXCOORD_0'][-1]=uvg; v=A['NORMAL'][i]*(1-s)+nm*s; NV['NORMAL'][-1]=(v/np.linalg.norm(v)).astype('f4')
    cid=len(NV['POSITION'])+b0
    for k in A: NV[k].append(A[k][ids[np.argmin(((X-c)**2).sum(1))]].copy())
    NV['POSITION'][-1]=c.astype('f4'); NV['TEXCOORD_0'][-1]=uvg; NV['NORMAL'][-1]=nm.astype('f4'); m=len(ids)
    for a_,b_ in zip(rows[:-1],rows[1:]):
        for q in range(m): q2=(q+1)%m; NT+=[[a_+q2,a_+q,b_+q],[a_+q2,b_+q,b_+q2]]
    for q in range(m): NT.append([rows[-1]+(q+1)%m,rows[-1]+q,cid])

A2={k:np.concatenate([A[k],np.array(NV[k]).astype(A[k].dtype)]) for k in A}; K2=np.concatenate([K,np.array(NT)]); print(len(I),len(K2))
json.dump({'I':K2.ravel().tolist(),**{k:[float(x) for x in np.array(v).ravel()] for k,v in NV.items()}},open('/home/claude/chars/oudi_fix.json','w'))
P=A2['POSITION']; UV=A2['TEXCOORD_0']; col=T[(UV[:,1]*2047).astype(int)%2048,(UV[:,0]*2047).astype(int)%2048].astype(int)
def view(K,yaw,pitch,S=700,c=(0.02,.75,-.12),z=2.6):
    cs,sn=np.cos(yaw),np.sin(yaw); Q=P-np.array(c); X=Q[:,0]*cs+Q[:,2]*sn; Z=-Q[:,0]*sn+Q[:,2]*cs; Y=Q[:,1]*np.cos(pitch)-Z*np.sin(pitch); Z=Q[:,1]*np.sin(pitch)+Z*np.cos(pitch); im=np.zeros((S,S,3),np.uint8)+90; k=S*z; u=X*k+S/2; v=S/2-Y*k; t=K; o=np.argsort(Z[t].mean(1)); n=A2['NORMAL'][t].mean(1); sh=.75+.35*np.clip(n@np.array([.5,.7,-.5]),-.4,1); cc=np.clip(col[t].mean(1)*sh[:,None],0,255); pts=np.stack([u[t],v[t]],-1); a=pts[:,1]-pts[:,0]; d=pts[:,2]-pts[:,0]; fr=(a[:,0]*d[:,1]-a[:,1]*d[:,0])<0
    for q in o: cv2.fillConvexPoly(im,np.round(pts[q]).astype(np.int32),tuple(int(x) for x in (cc[q] if fr[q] else [255,0,255])))
    return im
cv2.imwrite('/home/claude/chars/b2.jpg',np.hstack([view(K2,-1.57,0),view(K2,-2.4,.4),view(K2,1.2,.4)]))
