"""修手（2027-01-01，用户点过头的清单）：在 fixup.py 存盘以前调用，只动手，别的一个数都不变。
派派：左手多的一根收进指根，右手换成左手的镜像；甲溯、佑佑、甲寻：弯手指时折扁、裂缝、尖刺（权重）；佑佑指缝红调淡、甲溯红线、欧弟手腕绿色（贴图）。北北的手在 fixes.py 里修。汤团不动。"""
import numpy as np
from scipy.spatial import cKDTree
U=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def weld(P): _,i=np.unique(np.round(P/2e-5).astype(np.int64),axis=0,return_inverse=True); return i.ravel()
def normals(s,vs):
    "这些点的法线按现在的形状重算（同一位置的点用同一个）"
    o=s.o; w=weld(s.P); F=w[o.F[s.keep]]; Q=np.zeros((w.max()+1,3)); Q[w]=s.P; n=np.cross(Q[F[:,1]]-Q[F[:,0]],Q[F[:,2]]-Q[F[:,0]]); N=np.zeros_like(Q); [np.add.at(N,F[:,k],n) for k in range(3)]; s.N[vs]=U(N)[w[vs]].astype(np.float32)
def frame(s,sd):
    J=s.r.j; h=J[sd+'Hand']; f=U(J[sd+'HandMiddle1']-h); ax=J[sd+'HandPinky1']-J[sd+'HandIndex1']; ax=U(ax-f*(ax@f)); pal=U(np.cross(ax,f))*(1 if sd=='Left' else -1); return h,f,ax,pal
def dom(s): return np.array(s.o.names)[s.JI[np.arange(len(s.P)),s.JW.argmax(1)]]
def paipai(s):
    o=s.o; X=s.P-[s.x0,0,0]; D=dom(s); nm=list(o.names); m=np.isin(D,['LeftHandRing1','LeftHandRing2'])&(X[:,0]>.575)&(X[:,2]<.0150)&~((X[:,0]<.584)&(X[:,2]>.0125)); print('  第六根手指',len(np.unique(weld(s.P)[m])),'个点',flush=True)
    Q=X[m].copy(); up=Q[:,1]>.8610; Q[:]=np.where(up[:,None],[.5660,.8680,.0075],[.5660,.8535,.0075]); s.P[m]=(Q+[s.x0,0,0]).astype(np.float32) # 整根收成指缝里的两个点（手背一个、手心一个），中间的面自然就没了
    w=np.zeros((m.sum(),4),np.float32); w[:,:3]=.56,.22,.22; ji=np.zeros((m.sum(),4),s.JI.dtype); ji[:,:3]=[nm.index('LeftHand'),nm.index('LeftHandRing1'),nm.index('LeftHandPinky1')]; s.JW[m],s.JI[m]=w,ji # 指缝跟着手掌动，握拳时不冒尖
    F=o.F[s.keep]; near=np.unique(F[np.isin(weld(s.P)[F],weld(s.P)[m]).any(1)]); normals(s,near); o.P[:]=s.P
    # 右手和袖口以外的小臂：左边镜像，按右边骨头的长短缩放（接缝藏在袖口里；只换手的话手腕有一圈台阶）
    J=s.r.j; xn=(s.P[o.F]-[s.x0,0,0])[:,:,0].min(1); xx=(s.P[o.F]-[s.x0,0,0])[:,:,0].max(1); f=np.nonzero(s.keep&(o.mat==0)&((xn>.375)|((xx>.372)&(xn>.3)&(s.lab==2)))&((s.P[o.F])[:,:,1].min(1)>.78))[0]; vi,F=np.unique(o.F[f],return_inverse=True); F=F.reshape(-1,3); V=(s.P[vi]-[s.x0,0,0])*[-1,1,1]; N=s.N[vi]*[-1,1,1]
    jl=lambda k:(J['Left'+k]-[s.x0,0,0])*[-1,1,1]; jr=lambda k:J['Right'+k]-[s.x0,0,0]; r=.80; out=np.zeros_like(V); nn=np.zeros_like(V); W=np.zeros(len(V))
    def rot(a,b): # a 方向转到 b 方向
        v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
    t0=.06; Ll,Lr=(np.linalg.norm(j('Hand')-j('ForeArm')) for j in(jl,jr)); sl=(Lr-t0)/(Ll-t0); sm=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1))
    for b in set(s.JI[vi].ravel()):
        k=nm[b]; w=(s.JW[vi]*(s.JI[vi]==b)).sum(1)
        if not w.any(): continue
        k=k.replace('Left','')
        if not k.startswith('Hand'): a,a1,c,c1=jl('ForeArm'),jl('Hand'),jr('ForeArm'),jr('Hand'); d=U(a1-a); R=rot(d,U(c1-c)); q=V-a; t=q@d; out+=w[:,None]*(c+((np.where(t<t0,t,t0+(t-t0)*sl))[:,None]*d+(q-t[:,None]*d)*(1-(1-r)*sm((t-t0)/(Ll-t0)))[:,None])@R.T); nn+=w[:,None]*(N@R.T); W+=w; continue
        nx='HandMiddle1' if k=='Hand' else k[:-1]+str(int(k[-1])+1)
        a,a1,c,c1=jl(k),jl(nx),jr(k),jr(nx); d,e=U(a1-a),U(c1-c); R=rot(d,e); g=np.linalg.norm(c1-c)/np.linalg.norm(a1-a); q=V-a; t=q@d; lo=np.where((t<0)&(k=='Hand'),sl,np.clip(g,.66,.9) if k!='Hand' else g); pr=np.where((t<0)&(k=='Hand'),1-(1-r)*sm(1+t/(Ll-t0)),r)[:,None]; out+=w[:,None]*(c+((t*lo)[:,None]*d+(q-t[:,None]*d)*pr)@R.T); nn+=w[:,None]*(N@R.T); W+=w
    out/=W[:,None]; ji=s.JI[vi].copy(); mp=np.array([nm.index(k.replace('Left','Right')) for k in nm]); ji=mp[ji]
    s.kill((o.mat==1)|((o.mat==0)&(((s.lab==2)&(xn<-.380)&(xx<-.3))|(xx<-.378))&((s.P[o.F])[:,:,1].min(1)>.78))); s.mir=getattr(s,'mir',[])+[('handR',(out+[s.x0,0,0]).astype(np.float32),U(nn).astype(np.float32),F[:,::-1].astype(np.uint32),o.U[vi],nm,ji.astype(np.uint16),s.JW[vi])]
def weights(s,sd,P):
    "每个点归最近的那根手指；沿手指方向，过关节时平滑地从上一节换到下一节"
    J=s.r.j; h,f,ax,pal=frame(s,sd); L=np.linalg.norm(J[sd+'HandMiddle1']-h); nm=list(s.o.names); FN=['Thumb','Index','Middle','Ring','Pinky']; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); d=[]; W=np.zeros((len(P),len(nm)))
    def sd_(a,b): t=np.clip(((P-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(P-a-t[:,None]*(b-a),axis=1)
    Q={n:[J[f'{sd}Hand{n}{k}'] for k in(1,2,3,4)] for n in FN}; dist=np.stack([np.min([sd_(q[k],q[k+1]) for k in range(3)],0) for q in Q.values()],1); own=dist.argmin(1)
    for a,n in enumerate(FN):
        m=own==a; q=Q[n]; w1,w2=(.14*L,.10*L) if n!='Thumb' else (.20*L,.12*L); d1,d2,d3=U(q[1]-q[0]),U(U(q[1]-q[0])+U(q[2]-q[1])),U(U(q[2]-q[1])+U(q[3]-q[2])); p=P[m]; e1=sm(-w1,w1,(p-q[0])@d1); e2=sm(-w2,w2,(p-q[1])@d2)*e1; e3=sm(-w2,w2,(p-q[2])@d3)*e2
        for b,v in((sd+'Hand',1-e1),(f'{sd}Hand{n}1',e1-e2),(f'{sd}Hand{n}2',e2-e3),(f'{sd}Hand{n}3',e3)): W[np.nonzero(m)[0],nm.index(b)]+=v
    return W
def refine(s,sd):
    "这只手的每个三角形分成四个（外形不变，只是弯的时候更圆），再按 weights 重新分权重；手腕附近过渡回原来的权重"
    o=s.o; h,f,ax,pal=frame(s,sd); L=np.linalg.norm(s.r.j[sd+'HandMiddle1']-h); V=s.P[o.F]; c=V-h; D=dom(s); hand=(np.char.startswith(D,sd+'Hand')|(D==sd+'ForeArm'))[o.F].all(1); t=(c@f).max(1); fi=np.nonzero(s.keep&(o.mat==0)&hand&(t>.12*L))[0]
    vi,F=np.unique(o.F[fi],return_inverse=True); F=F.reshape(-1,3); e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); E,iv=np.unique(e,axis=0,return_inverse=True); iv=iv.ravel().reshape(3,-1)+len(vi); mid=lambda A:np.concatenate([A[vi],(A[vi][E[:,0]]+A[vi][E[:,1]])/2])
    P,N,T=mid(s.P.astype(float)),U(mid(s.N.astype(float))),mid(o.U.astype(float)); A=np.zeros((len(s.P),len(o.names))); r=np.arange(len(s.P)); [np.add.at(A,(r,s.JI[:,k]),s.JW[:,k]) for k in range(4)]; A=mid(A); a,b,c_=iv[0],iv[1],iv[2]; G=np.concatenate([np.c_[F[:,0],a,c_],np.c_[F[:,1],b,a],np.c_[F[:,2],c_,b],np.c_[a,b,c_]])
    k=np.clip(((P-h)@f/L-.16)/.25,0,1)[:,None] # 和没加密的面相接的那一圈：权重照旧，不然弯手指时会裂开一条缝
    w=weld(s.P); rest=np.ones(len(o.F),bool); rest[fi]=0; out=np.unique(w[o.F[rest&s.keep]]); bd=np.isin(w[vi],out); eo=np.sort(w[o.F[rest&s.keep]][:,[[0,1],[1,2],[2,0]]].reshape(-1,2),1); es=set(map(tuple,eo)); be=np.array([tuple(sorted((w[vi[x]],w[vi[y]]))) in es for x,y in E]); k[np.r_[bd,be]]=0
    B=A*(1-k)+weights(s,sd,P)*k; q=np.argsort(-B,1)[:,:4]; v=np.take_along_axis(B,q,1); v/=v.sum(1,keepdims=True); dead=np.zeros(len(o.F),bool); dead[fi]=1; s.kill(dead)
    s.mir=getattr(s,'mir',[])+[('hand'+sd[0],P.astype(np.float32),N.astype(np.float32),G.astype(np.uint32),T.astype(np.float32),list(o.names),q.astype(np.uint16),v.astype(np.float32))]; print('  加密',s.id,sd,len(fi),'→',len(G),'面',flush=True)
def handtex(s,mi=0,sides=('Left','Right')):
    o=s.o; ok,P,N,T=o.texel(mi); m=np.zeros(len(P),bool)
    for sd in sides: h,f,ax,pal=frame(s,sd); m|=(np.linalg.norm(P-h,axis=1)<.20)&(((P-h)@f)>-.01)
    return ok,P,N,m
def calm(s,k,sides,lo=.0,where=None):
    "手上发红的地方往这只手的平均肤色靠，k=靠多少；明暗保留"
    for sd in sides:
        ok,P,N,m=handtex(s,0,(sd,)); T_=s.o.texel(0)[3]; im=s.o.im[0,'map'].reshape(-1,3); c=im[ok]; sk=m&(s.lab[T_]==2)&(c[:,0]>c[:,1])&(c[:,1]>c[:,2]*.8)&(c[:,0]>.55)
        if where: sk&=where(P,N,sd)
        md=np.median(c[m&(c[:,0]>.6)],0); red=c[:,0]/np.maximum(c[:,1],.05)-md[0]/md[1]; t=(k*np.clip((red-lo)/.10,0,1))[:,None]*sk[:,None]; tgt=md*np.clip(c.max(1)/md.max(),.9,1.03)[:,None]; im[ok]=(c*(1-t)+tgt*t).astype(im.dtype); print('  手上的红',s.id,sd,int((t>.1).sum()),flush=True)
def youyou(s): calm(s,.62,('Left','Right'),.02); refine(s,'Right'); refine(s,'Left')
def jiashuo(s): calm(s,1.,('Left',),.03); calm(s,.5,('Right',),.05); refine(s,'Right'); refine(s,'Left')
def jiaxun(s): refine(s,'Left'); refine(s,'Right')
def oudi(s):
    "手腕上沾的绿、黑：皮肤那几块面上，一律换成这只手的平均肤色"
    o=s.o; ok,P,N,T=o.texel(0); im=o.im[0,'map'].reshape(-1,3); c=im[ok]
    for sd in('Left','Right'):
        h,f,ax,pal=frame(s,sd); t=(P-h)@f; d=np.linalg.norm(P-h,axis=1); m=(d<.085)&(t<.030)&(s.lab[T]==2); md=np.median(c[(d<.09)&(t>.01)&(s.lab[T]==2)&(c[:,0]>.7)],0); bad=np.clip((np.abs(c-md).max(1)-.05)/.06,0,1)*m; bad*=np.clip((.030-t)/.008,0,1); im[ok]=c=(c*(1-bad[:,None])+md*bad[:,None]).astype(im.dtype); print('  手腕',sd,int((bad>.5).sum()),md.round(2),flush=True)
    refine(s,'Left'); refine(s,'Right')
ALL=dict(paipai=paipai,youyou=youyou,jiashuo=jiashuo,jiaxun=jiaxun,oudi=oudi)
def fix(s): ALL.get(s.id,lambda s:0)(s)
