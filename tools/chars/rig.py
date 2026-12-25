"""骨架和权重：T 字姿势下按位置算权重，手指按最近骨段算。"""
import json, numpy as np
from kit import ss
SP=['Hips','Spine','Spine1','Spine2','Neck','Head']
class Rig:
    def __init__(s,id):
        d=json.load(open(f'/home/claude/skel/{id}.json')); s.j={k:np.array(v) for k,v in d['j'].items()}; s.names=[n for n in d['names'] if not n.endswith('_End')]; s.ix={n:i for i,n in enumerate(s.names)}; s.x0=s.j['Hips'][0]; s.id=id
    def __getitem__(s,k): return s.j[k]
    def top(s,D):
        "D: (n, 骨数) → 四个"
        i=np.argsort(-D,1)[:,:4]; w=np.take_along_axis(D,i,1); w[w<.01]=0; w/=w.sum(1,keepdims=True); return i,w
    def rigid(s,name):
        return lambda P:(np.tile([s.ix[name],0,0,0],(len(P),1)),np.tile([1.,0,0,0],(len(P),1)))
    def mix(s,fn):
        "fn(P) → {骨名: 权重}"
        def g(P):
            D=np.zeros((len(P),len(s.names))); 
            for k,w in fn(P).items(): D[:,s.ix[k]]+=w
            return s.top(D)
        return g
    def dense(s,P,arm=1.,leg=1.,soft=1.,side=0.):
        J=s.j; D=np.zeros((len(P),len(s.names))); x,y=P[:,0]-s.x0,P[:,1]; Y=[J[k][1] for k in SP]
        # 躯干：按高度在脊柱各节之间过渡
        c=[(Y[i]+Y[i+1])/2 for i in range(5)]; g=[ss(Y[i]+(c[i]-Y[i])*.2,Y[i+1]+(Y[i+1]-c[i])*.2,y) for i in range(5)]; t=np.ones(len(P))
        for i in range(5): D[:,s.ix[SP[i]]]=t*(1-g[i]); t=t*g[i]
        D[:,s.ix['Head']]=t
        for sd,sg in(('Left',1),('Right',-1)):
            X=x*sg; sh,el,wr=(abs(J[sd+k][0]-s.x0) for k in('Arm','ForeArm','Hand')); sy=J[sd+'Arm'][1]; L=wr-sh
            low=ss(sy-.33*L*.8,sy-.12*L,y) # 腋下往下的躯干侧面不跟手臂
            A=ss(sh-.10*L*soft,sh+.13*L*soft,X)*np.maximum(low,ss(sh+.10*L,sh+.2*L,X)*(1-side*(1-ss(sy-.40*L,sy-.27*L,y))))*arm; F=ss(el-.10*L,el+.10*L,X); H=ss(wr-.05*L,wr+.03*L,X)
            cl=ss(.25*sh,.95*sh,X)*(1-A)*ss(sy-.18*L,sy+.02*L,y)*.75
            D*=(1-A-cl)[:,None]; D[:,s.ix[sd+'Shoulder']]+=cl; D[:,s.ix[sd+'Arm']]+=A*(1-F); D[:,s.ix[sd+'ForeArm']]+=A*F*(1-H); D[:,s.ix[sd+'Hand']]+=A*F*H
        if leg:
            hy=J['LeftUpLeg'][1]; ky=J['LeftLeg'][1]; ay=J['LeftFoot'][1]; Lg=hy-ky
            lg=ss(hy+.02*Lg,hy-.38*Lg,y)*leg*(1-ss(J['LeftArm'][0]*1.05,J['LeftArm'][0]*1.4,np.abs(x))*ss(hy-.1*Lg,hy+.2*Lg,y)); sx=ss(-.18*Lg,.18*Lg,x); sx=np.where(y<hy-.45*Lg,x>0,sx)
            kn=ss(ky+.16*Lg,ky-.16*Lg,y); an=ss(ay+.03,ay-.02,y)
            D*=(1-lg)[:,None]
            for sd,q in(('Left',sx),('Right',1-sx)):
                w=lg*q; D[:,s.ix[sd+'UpLeg']]+=w*(1-kn); D[:,s.ix[sd+'Leg']]+=w*kn*(1-an); D[:,s.ix[sd+'Foot']]+=w*kn*an
        return D
    def body(s,**k): return lambda P:s.top(s.dense(P,**k))
    def foot(s,sd):
        a,t=s.j[sd+'Foot'],s.j[sd+'ToeBase']; u=np.array([t[0]-a[0],0,t[2]-a[2]]); l=np.linalg.norm(u); u/=l
        def g(P):
            q=(P-a)@u; k=ss(l*.80,l*1.12,q); up=ss(a[1]+.0,a[1]+.05,P[:,1])*(1-k); D=np.zeros((len(P),len(s.names))); D[:,s.ix[sd+'ToeBase']]=k; D[:,s.ix[sd+'Leg']]=up; D[:,s.ix[sd+'Foot']]=1-k-up; return s.top(D)
        return g
    def hand(s,sd):
        J=s.j; F=['Thumb','Index','Middle','Ring','Pinky']; 
        def g(P):
            seg=[];nm=[]
            for f in F:
                q=[J[f'{sd}Hand{f}{i}'] for i in(1,2,3,4)]
                for i in range(3): seg.append((q[i],q[i+1])); nm.append(f'{sd}Hand{f}{i+1}')
            seg.append((J[sd+'Hand'],(J[sd+'HandIndex1']+J[sd+'HandPinky1'])/2)); nm.append(sd+'Hand')
            for f in F[1:]: seg.append((J[sd+'Hand'],J[f'{sd}Hand{f}1'])); nm.append(sd+'Hand')
            d=[]
            for a,b in seg: ab=b-a; t=np.clip(((P-a)@ab)/(ab@ab),0,1); d.append(np.linalg.norm(P-a-t[:,None]*ab,axis=1))
            d=np.stack(d,1); w=np.exp(-((d-d.min(1,keepdims=True))/.0028)**1.0*1.); fi=np.array([i//3 if i<15 else -1 for i in range(len(seg))]); own=fi[np.argmin(d,1)]; w=np.where((fi[None]==own[:,None])|(fi[None]==-1)|(own[:,None]==-1),w,0) # 手指之间不串权重
            D=np.zeros((len(P),len(s.names))); 
            for i,k in enumerate(nm): D[:,s.ix[k]]=np.maximum(D[:,s.ix[k]],w[:,i])
            wr=ss(J[sd+'Hand'][0]*1,J[sd+'Hand'][0]+(.03 if sd=='Left' else -.03),P[:,0]); D*=wr[:,None]; D[:,s.ix[sd+'ForeArm']]+=(1-wr)*.6; D[:,s.ix[sd+'Hand']]+=(1-wr)*.4; return s.top(D/D.sum(1,keepdims=True))
        return g
