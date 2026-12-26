# 找出欧弟肩上的小鸟（顶点 100% 跟着 LeftShoulder 骨头的那一块）。先跑一次把底色贴图存成 oudi.npz；补洞在 oudi_bird_b.py
import numpy as np,cv2,json,struct,glob
f=glob.glob('/mnt/user-data/uploads/*/deliveries/*/oudi/*.glb')[0]; b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[20+n+8:]
def acc(i):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); T={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; s=v.get('byteStride'); d=np.dtype(T)
    if s and s!=d.itemsize*k: return np.stack([np.frombuffer(B,d,k,o+s*q) for q in range(a['count'])])
    return np.frombuffer(B,d,a['count']*k,o).reshape(-1,k)
p=J['meshes'][0]['primitives'][0]; A={k:acc(v) for k,v in p['attributes'].items()}; I=acc(p['indices']).reshape(-1,3).astype(int); P=A['POSITION']; UV=A['TEXCOORD_0']; T=np.load('/home/claude/chars/oudi.npz')['T']
jn=[J['nodes'][q].get('name') for q in J['skins'][0]['joints']]; ls=jn.index('LeftShoulder'); w=A['WEIGHTS_0']; j=A['JOINTS_0']; ful=((w>.9995)&(j==ls)).any(1)
key=np.round(P*2e4).astype(int); _,wid=np.unique(key,axis=0,return_inverse=True); wid=wid.ravel()
col=T[(UV[:,1]*2047).astype(int)%2048,(UV[:,0]*2047).astype(int)%2048].astype(int); green=(col[:,1]>col[:,2]*1.35)&(col[:,1]>col[:,0]*1.35)
W=np.zeros(wid.max()+1,bool); W[wid[ful]]=1
S=W[wid]; tri=S[I].all(1)&(~(green[I].sum(1)>=2)|(P[I][...,1].mean(1)>.735))
def loops(I):
    E={}; 
    for t in wid[I]:
        for a,c in((0,1),(1,2),(2,0)): E[(t[a],t[c])]=1
    B_=[e for e in E if (e[1],e[0]) not in E]; nx={}; 
    for a,c in B_: nx.setdefault(a,[]).append(c)
    L=[]
    while nx:
        s=next(iter(nx)); l=[s]; c=s
        while c in nx:
            q=nx[c].pop(); 
            if not nx[c]: del nx[c]
            c=q
            if c==s: break
            l.append(c)
        L.append(l)
    return L
if __name__=='__main__':
    K=I[~tri]; print('full',S.sum(),'removed tris',tri.sum()); first={}; 
    for i,q in enumerate(wid): first.setdefault(q,i)
    base={tuple(sorted(l)) for l in loops(I)}
    for l in loops(K):
        if tuple(sorted(l)) in base: continue
        X=P[[first[q] for q in l]]; print('loop',len(l),X.min(0).round(3),X.max(0).round(3))
    def view(K,yaw,pitch,S=700,c=(0.02,.75,-.12),z=2.6):
        cs,sn=np.cos(yaw),np.sin(yaw); Q=P-np.array(c); X=Q[:,0]*cs+Q[:,2]*sn; Z=-Q[:,0]*sn+Q[:,2]*cs; Y=Q[:,1]*np.cos(pitch)-Z*np.sin(pitch); Z=Q[:,1]*np.sin(pitch)+Z*np.cos(pitch); im=np.zeros((S,S,3),np.uint8)+90; k=S*z; u=X*k+S/2; v=S/2-Y*k; t=K; o=np.argsort(Z[t].mean(1)); cc=col[t].mean(1); pts=np.stack([u[t],v[t]],-1); a=pts[:,1]-pts[:,0]; d=pts[:,2]-pts[:,0]; fr=(a[:,0]*d[:,1]-a[:,1]*d[:,0])<0
        for q in o: cv2.fillConvexPoly(im,np.round(pts[q]).astype(np.int32),tuple(int(x) for x in (cc[q] if fr[q] else [255,0,255])))
        return im
    cv2.imwrite('/home/claude/chars/b.jpg',np.vstack([np.hstack([view(q,-1.57,0),view(q,-2.4,.4),view(q,1.2,.4)]) for q in(I,K)]))
