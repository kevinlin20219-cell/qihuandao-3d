"""逐个修人物。python3 fixup.py <id...|all>。保留原造型：脸换成干净面片，头发 / 皮肤 / 衣服互相串的颜色按部位归位，材质改哑光，坏面拆掉，破口补上。"""
import sys, os, json, subprocess, time
import numpy as np, cv2
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from face import *; from kit import *; from bake import noise, part, build, L, fp, ip, ctypes
from rig import Rig
OUT='/home/claude/chars_out'; BK='/home/claude/fx'
HAIR,SKN,CLO=1,2,3
def vavg(P,C,W,Q,h=.005,s=1.4):
    "三维邻域平均：把点云颜色摊到 h 米的格子里做高斯，再在 Q 处取值"
    lo=np.minimum(P.min(0),Q.min(0))-h*4; n=(np.ceil((np.maximum(P.max(0),Q.max(0))-lo)/h).astype(int)+5); i=np.floor((P-lo)/h).astype(int); k=np.ravel_multi_index(i.T,n); g=np.stack([np.bincount(k,W*C[:,c],np.prod(n)) for c in range(3)]+[np.bincount(k,W,np.prod(n))],-1).reshape(*n,4).astype(np.float32); f=np.stack([gaussian_filter(g[...,c],s) for c in range(4)],-1); f2=np.stack([gaussian_filter(g[...,c],s*4) for c in range(4)],-1)
    q=(Q-lo)/h-.5; j=np.floor(q).astype(int); t=q-j; r=np.zeros((len(Q),4),np.float32); r2=r.copy()
    for a in range(8): d=np.array([a&1,(a>>1)&1,a>>2]); w=np.prod(np.where(d,t,1-t),1)[:,None]; m=tuple((j+d).T); r+=f[m]*w; r2+=f2[m]*w
    w=np.clip(r[:,3:]/(r[:,3].max()*1e-4+1e-9),0,1); return r[:,:3]/np.maximum(r[:,3:],1e-9)*w+r2[:,:3]/np.maximum(r2[:,3:],1e-9)*(1-w), r2[:,3]
def ishair(c): l=luma(c); return (l<.47)&(c[...,0]>=c[...,1]*1.02)&(c[...,1]>=c[...,2]*.92)&(c[...,0]-c[...,2]<.33)
def _grid(P,close=True):
    a,b=P.shape[:2]; v=P.reshape(-1,3); j=np.arange(b if close else b-1); i=np.arange(a-1)[:,None]*b; q=i+j[None]; r=i+((j+1)%b)[None]; f=np.concatenate([np.stack([q,r,r+b],-1).reshape(-1,3),np.stack([q,r+b,q+b],-1).reshape(-1,3)]).astype(np.int32); n=normals(v,f); return v.astype(np.float32),n.astype(np.float32),f,np.c_[np.repeat(np.linspace(0,1,a),b),np.tile(np.arange(b)/(b if close else b-1),a)]
NY=dict(tangtuan=1.066,hanhan=1.062,jiaxun=.970,paipai=.909,beibei=.855,youyou=.815,oudi=.833,jiashuo=.659)
class Fix:
    def __init__(s,id):
        s.id=id; s.o=o=Old(id); s.f=Face(o); s.r=Rig(id); s.c=s.f.c; s.x0=s.r.x0; s.keep=~s.f.drop(); s.col=o.fcol(); s.cen=o.P[o.F].mean(1); s.fn=unit(np.cross(o.P[o.F[:,1]]-o.P[o.F[:,0]],o.P[o.F[:,2]]-o.P[o.F[:,0]])); s.area=np.linalg.norm(np.cross(o.P[o.F[:,1]]-o.P[o.F[:,0]],o.P[o.F[:,2]]-o.P[o.F[:,0]]),axis=1)/2; s.parts=[]; s.opt=dict(parts=[],fac={}); s.chin=s.c['y0']; s.N=o.N.copy(); s.P=o.P.copy(); s.JW=o.JW.copy(); s.JI=o.JI.copy(); s.extra=[]
        J=s.r.j; s.fr=None; s.neck=lambda y:(s.x0,np.interp(y,[J['Neck'][1],J['Head'][1]],[J['Neck'][2],J['Head'][2]])); s.lab=s.label()
    def rad(s,P): ax=np.array(s.neck(P[:,1]) [1]); d=np.c_[P[:,0]-s.x0,P[:,2]-ax]; r=np.linalg.norm(d,axis=1); return r,d/np.maximum(r,1e-6)[:,None]
    def label(s):
        c=s.col; L=np.where(isskin(c),SKN,np.where(ishair(c)&(s.cen[:,1]>s.chin-.02),HAIR,CLO)); r,d=s.rad(s.cen); out=(s.fn[:,[0,2]]*d).sum(1)
        T=cKDTree(s.cen); hd=np.nonzero(s.cen[:,1]>s.chin-.12)[0]; 
        for it in range(2): # 邻近投票，抹掉小斑
            _,q=T.query(s.cen[hd],k=10); same=(s.fn[q]*s.fn[hd][:,None]).sum(-1)>.2; w=np.sqrt(s.area[q])*same; w[:,0]*=2.; v=np.stack([(w*(L[q]==k)).sum(1) for k in(1,2,3)],1); L[hd]=v.argmax(1)+1
        L[(L==SKN)&(s.cen[:,1]<s.chin+.004)&(r>.095)&(np.abs(s.cen[:,0]-s.x0)<.27)]=CLO; L[(L==SKN)&(s.cen[:,1]<s.chin+.02)&(s.cen[:,2]<-.085)]=CLO
        L[(L==SKN)&(np.abs(s.cen[:,0]-s.x0)<.27)&((s.cen[:,1]<NY[s.id])|((s.cen[:,1]<s.chin-.018)&(r>.068)))]=CLO
        if s.id in('tangtuan','jiaxun','jiashuo'): L[(L==HAIR)&(s.cen[:,1]<s.chin+.008)]=CLO
        if s.id=='hanhan': L[(L==CLO)&(s.cen[:,1]>s.chin+.012)&(s.cen[:,1]<1.33)]=HAIR
        if s.id=='paipai': L[(L==HAIR)&(s.cen[:,1]<s.chin+.012)&(np.abs(s.cen[:,0]-s.x0)>.062)&(np.abs(s.cen[:,0]-s.x0)<.15)&(s.cen[:,2]>.02)]=CLO; L[(L==HAIR)&(np.abs(s.cen[:,0]-s.x0)>.128)&(s.cen[:,1]>1.10)&(s.cen[:,1]<1.30)&(luma(c)>.36)]=CLO
        if s.id=='tangtuan': L[(L!=CLO)&(s.cen[:,1]<1.215)&(r<.14)&(c[:,1]>c[:,0]*.78)&(luma(c)<.62)&(c[:,2]<c[:,1]*.75)]=CLO
        if s.id=='paipai': L[(L==SKN)&(s.cen[:,1]>1.10)&((s.cen[:,1]>1.205)|(np.abs(s.cen[:,0]-s.x0)>.130)|(s.cen[:,2]<-.09))]=CLO
        # 耳朵窝里的暗色块也是皮肤
        ey=c0=s.c['eL'][1]; w=np.abs(s.f.X[s.f.M]-s.x0); hw=np.percentile(w,99); s.ears=[]
        for sg in(-1,1):
            q=(L==SKN)&((s.cen[:,0]-s.x0)*sg>hw+.004)&(np.abs(s.cen[:,1]-ey+.008)<.045)
            if q.sum()<20: continue
            q&=np.abs(s.cen[:,2]-s.neck(ey)[1]+.01)<.045; e=np.average(s.cen[q],axis=0,weights=s.area[q]) if q.sum()>10 else np.array([9.,9,9]); s.ears.append(e); d3=np.linalg.norm((s.cen-e)*[1.,1,1],axis=1); z=np.nonzero((d3<.040)&(L!=SKN)&((s.cen[:,0]-s.x0)*sg>hw-.004))[0]; _,qq=T.query(s.cen[z],k=36); v=(np.sqrt(s.area[qq])*(L[qq]==SKN)).sum(1)/np.sqrt(s.area[qq]).sum(1); L[z[(v>.52)|((v>.34)&(d3[z]<.017))]]=SKN
        # 脖子一圈：朝外的是脖子，朝里的是帽兜内侧
        # 飘在脸前面的「肤色」其实是串了色的发丝
        u,v=s.f.px(s.cen[:,0],s.cen[:,1]); inb=(u>0)&(u<SZ)&(v>0)&(v<SZ); iu,iv=np.clip(u.astype(int),0,SZ-1),np.clip(v.astype(int),0,SZ-1); dz=s.cen[:,2]-s.f.Zs[iv,iu]; vu,vv=s.f.px(s.o.P[:,0],s.o.P[:,1]); vD=np.where((vu>0)&(vu<SZ)&(vv>0)&(vv<SZ),s.f.D[np.clip(vv.astype(int),0,SZ-1),np.clip(vu.astype(int),0,SZ-1)],0)[s.o.F].min(1); s.flap=inb&(vD>.0024)&(L==SKN)&(dz>-.004)&(dz<.012)&(s.cen[:,1]>s.c['eL'][1]+.012)&((s.fn[:,2]<.15)|(dz<.0045)); dm=cv2.distanceTransform((~s.f.M).astype(np.uint8),cv2.DIST_L2,5)/PPM; L[inb&(dm[iv,iu]<.045)&(L==SKN)&(dz>.0050)&(dz<.08)&(s.cen[:,1]>s.c['eL'][1]+.034)]=HAIR; L[inb&(s.f.D[iv,iu]>0)&(L==SKN)&(dz>np.where(s.cen[:,1]>s.c['eL'][1]+.03,.0020,.0035))&(dz<.08)&(s.cen[:,1]>s.c['nos'][1]+.012)]=HAIR; s.stain=inb&(s.f.D[iv,iu]>.004)&(np.abs(dz)<.0022)
        z=(s.cen[:,1]<s.chin+.012)&(s.cen[:,1]>s.chin-.075)&(r<.095); L[z&(out<-.15)&(L==SKN)]=CLO; s.out,s.rr=out,r; return L
    def soft(s,P,K,n,h=.0020,sg=1.25,own=.0):
        "把每像素的类别在三维里抹匀，得到平滑的分界（不再跟着三角形走）。返回 (n 像素, n 类) 概率"
        r=np.zeros((len(P),n))
        for a in range(0,n,3): t=np.stack([(K==b).astype(float) if b<n else np.zeros(len(P)) for b in range(a,a+3)],1); v,_=vavg(P,t,np.ones(len(P)),P,h,sg); r[:,a:min(a+3,n)]=v[:,:min(3,n-a)]
        if own: r=r*(1-own)+own*np.eye(n)[K]
        return r/np.maximum(r.sum(1,keepdims=True),1e-9)
    def snap(s,mi=0,skin_h=.0045):
        "头和脖子一带：头发、皮肤、衣服各归各的颜色，分界平滑"
        o=s.o; ok,P,N,T=o.texel(mi); im=o.im[mi,'map'].reshape(-1,3); c=im[ok]; hd=np.nonzero((P[:,1]>s.chin-.085)&s.keep[T]&((np.abs(P[:,0]-s.x0)<.27)|(P[:,1]>s.chin+.05)))[0]; p,x,L=P[hd],c[hd],s.lab[T[hd]]
        sk=isskin(x); ha=ishair(x); p_=p; K=np.where(L==SKN,0,np.where(L==HAIR,1,2)); K2=np.where(sk,0,np.where(ha,1,2)); pr=.62*(.5*s.soft(p,K,3)+.5*s.soft(p,K,3,.0034,1.3))+.38*s.soft(p,K2,3,.0016,1.0)*np.array([1,1,.0]); pr[:,2]=np.where(L==CLO,np.maximum(pr[:,2],.0)+.38*(~sk&~ha),pr[:,2]); pr+=.10*np.eye(3)[K]; pr/=pr.sum(1,keepdims=True); own_=(L==CLO)&~sk&~ha; pr[own_]=[0,0,1]; k=pr.argmax(1)
        q=(L==SKN)&sk; a,_=vavg(p[q],x[q],np.ones(q.sum()),p,skin_h,1.2); g=sk&(L==SKN)&(np.abs(x-a).max(1)<.09); S_,_=vavg(p[g],x[g],np.ones(g.sum()),p,skin_h,1.5); ear=np.min([np.linalg.norm(p-e,axis=1) for e in s.ears]+[np.full(len(p),9.)],0); g2=g&(np.linalg.norm(x-np.median(x[g],0),axis=1)<.20); B_,_=vavg(p[g2],x[g2],np.ones(g2.sum()),p,.013,1.8); hw_=np.percentile(np.abs(s.f.X[s.f.M]-s.x0),99); er_=ss(hw_+.009,hw_+.019,np.abs(p[:,0]-s.x0))*ss(.060,.045,ear)*(ss(max(e[2] for e in s.ears)+.026,max(e[2] for e in s.ears)+.014,p[:,2]) if s.ears else 1); t_=(1-er_)[:,None]; S_=S_*(1-t_)+B_*t_; F_=s.f; dm=cv2.distanceTransform((~F_.M).astype(np.uint8),cv2.DIST_L2,5)/PPM; u,v=F_.px(p[:,0],p[:,1]); iu,iv=np.clip(u.astype(int),0,SZ-1),np.clip(v.astype(int),0,SZ-1); wf=(ss(.034,.004,dm[iv,iu])*ss(.045,.020,F_.Zs[iv,iu]-p[:,2])*(1-er_))[:,None]; S_=S_*(1-wf)+F_.skin[iv,iu]*wf
        q=(L==HAIR)&ha; H_,_=vavg(p[q],x[q],np.ones(q.sum()),p,.008,1.3); bad=(~ha)|(luma(x)-luma(H_)>.15); H2=np.where(bad[:,None],H_*(.90+.24*noise(p*[1,.35,1],420))[:,None],x)
        qh=(L==HAIR)&ha; Hm=np.median(x[qh],0); s.hairm=Hm; lh=luma(H2)[:,None]; lm=luma(Hm); tg=Hm*(np.minimum(lh,lm*1.5)/lm); dv=np.abs(H2/np.maximum(lh,.02)-Hm/lm).max(1)[:,None]; tw=np.maximum(ss(.07,.26,dv),ss(1.6,2.4,lh/lm))*.94*ss(s.chin+.0,s.chin+.03,p[:,1])[:,None]; H2=H2*(1-tw)+tg*tw; ed=np.clip((pr[:,1]-pr[:,0])/.50*.5+.5,0,1)[:,None]; ed=ed*ed*(3-2*ed); y=np.where((k<2)[:,None],S_*(1-ed)+H2*ed,x); y=np.where((k==2)[:,None],x,y); c[hd]=y; im[ok]=c; s.cls=getattr(s,'cls',{}); t=np.full(len(ok),2); t[hd]=k; s.cls[mi]=t; s.pad(mi)
    def comps(s,m):
        "连通块：m 里的三角形按共点连起来 → 每个三角形的块号、块面积"
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
        o=s.o; i=np.nonzero(m)[0]; _,w=np.unique(np.round(o.P/2e-4).astype(np.int64),axis=0,return_inverse=True); F=w.reshape(-1)[o.F[i]]; n=w.max()+1; g=coo_matrix((np.ones(len(i)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(n,n)); _,l=cc(g,False); r=np.full(len(m),-1); r[i]=l[F[:,0]]; A=np.bincount(l[F[:,0]],s.area[i],l.max()+1); return r,A
    def crumbs(s,m=None,A=1.2e-4,all_=False,log=True):
        "小碎片：和别的面不相连、总面积小于 A（平方米）的，拆掉"
        q=s.keep if m is None else s.keep&m; r,a=s.comps(q); k=(r>=0)&(a[r]<A); s.kill(k); log and print('  碎片',s.id,int(k.sum()),flush=True); return k
    def collar(s,yf,yb,col,r=None,h=.011,th=.0050,mat='plain',tilt=0.,name='collar',ribs=64,W=None):
        "脖子上一圈干净的罗纹领口，盖住内搭和脖子的交界"
        n=64; a=np.arange(n)/n*2*np.pi; cs=np.cos(a); y=yf+(yb-yf)*(.5-.5*cs)**.8; o=s.o; q=np.nonzero((s.lab==SKN)&s.keep&(s.out>.1)&(s.rr<.075)&(s.cen[:,1]>min(yf,yb)-.012)&(s.cen[:,1]<max(yf,yb)+.022))[0]; an=np.arctan2(s.cen[q,0]-s.x0,s.cen[q,2]-s.neck(s.cen[q,1])[1]); R_=np.array([(lambda d:np.percentile(s.rr[q][d<.45],80) if (d<.45).sum()>3 else np.nan)(np.abs((an-b+np.pi)%(2*np.pi)-np.pi)) for b in a]); R_=np.where(np.isnan(R_),np.nanmedian(R_) if np.isfinite(R_).any() else .045,R_); R_=np.minimum(R_,np.nanmedian(R_)*1.25); R_=np.convolve(np.r_[R_[-6:],R_,R_[:6]],np.ones(13)/13,'valid'); R_=R_ if r is None else np.full(n,r); print('  领口半径',s.id,R_.round(3)[::16],flush=True)
        prof=[(-.0030,.0),(.0008,.0010),(.0024,.0),(.0034+tilt*.3,-h*.35),(.0040+tilt*.7,-h*.72),(.0038+tilt,-h),(.0005+tilt,-h-.0022),(-.0040,-h-.0010)]; rows=[]
        for dr,dy in prof: rr=R_+dr*(th/.005); rows.append(np.c_[s.x0+np.sin(a)*rr,y+dy,np.asarray(s.neck(y)[1])+cs*rr])
        G=np.array(rows+[rows[0]]); v,nv,f,st=_grid(G,True); ce=G.mean((0,1)); w=v-ce; 
        if (nv[n*3:n*4]*(v[n*3:n*4]-ce)*[1,0,1]).sum()<0: f=f[:,::-1].copy(); nv=-nv
        c0=hx(col); 
        def pf(q): u=np.sin(np.arctan2(q.P[:,0]-s.x0,q.P[:,2]-ce[2])*ribs); return np.clip(c0*(1-.055*(u<-.2)-.08*ss(.80,1.,q.st[:,0]))[:,None],0,1),.9
        s.add(part(name,(v,nv,f,st),pf,W or s.nearW((s.lab!=HAIR)&(s.cen[:,1]<yb+.02)&(s.cen[:,1]>yf-.05)&(s.rr<.09)),dens=1.1,mat='cloth',ao=.5))
    def pad(s,mi):
        "边缘外扩，免得接缝漏色"
        o=s.o; ok=o.texel(mi)[0]; t=o.tex; im=o.im[mi,'map']; m=np.zeros(t*t,np.float32); m[ok]=1; m=m.reshape(t,t); b=cv2.GaussianBlur(im*m[...,None],(0,0),2.); w=cv2.GaussianBlur(m,(0,0),2.); u=(m<.5)&(w>.01); im[u]=(b/np.maximum(w,1e-4)[...,None])[u]
    def paint(s,fn,mi=0,rough=None,flat=False):
        "fn(P,N,c)→(蒙版, 新颜色)；按三维位置改颜色"
        o=s.o; ok,P,N,T=o.texel(mi); im=o.im[mi,'map'].reshape(-1,3); c=im[ok]; m,q=fn(P,N,c); m=np.asarray(m,float); im[ok]=c+(q-c)*m[:,None]
        if rough is not None: r=o.im[mi,'roughnessMap'].reshape(-1,3); r[ok,1]=r[ok,1]+(rough-r[ok,1])*m
        if flat: n=o.im[mi,'normalMap'].reshape(-1,3); n[ok]=n[ok]+(np.array([.5,.5,1])-n[ok])*m[:,None]
    def matte(s,mi=0,cloth=.84,skin=.62,hair=.58,metal=False):
        s.lab[(s.lab==CLO)&isskin(s.col)&(np.abs(s.cen[:,0]-s.x0)<.075)&(np.abs(s.cen[:,1]-s.chin)<.022)&(s.cen[:,2]>.045)&(s.fn[:,1]<-.2)]=SKN; o=s.o; ok,P,N,T=o.texel(mi); r=o.im[mi,'roughnessMap'].reshape(-1,3); g=r[ok]; L=s.lab[T]; sk=isskin(o.im[mi,'map'].reshape(-1,3)[ok]); t=np.where(sk,skin,np.where(L==HAIR,hair,cloth)); g[:,1]=np.where(sk,skin,np.maximum(g[:,1]*.25+t*.75,t*.94)); g[:,2]=0 if not metal else g[:,2]*metal; r[ok]=g
        n=o.im[mi,'normalMap'].reshape(-1,3); q=n[ok]; k=sk&(P[:,1]>s.chin-.08); q[k]=q[k]*.15+np.array([.5,.5,1])*.85; n[ok]=q
    def smooth_skin(s,h=.014):
        "耳朵、脸侧、脖子的法线重算：去掉三角折面"
        o=s.o; vs=np.zeros(len(o.P),bool); vs[np.unique(o.F[(s.lab==SKN)&s.keep&(s.cen[:,1]>s.chin-.08)])]=1; i=np.nonzero(vs)[0]; fi=np.nonzero(vs[o.F].any(1)&s.keep&(s.lab==SKN))[0]; T=cKDTree(s.cen[fi]); N=np.zeros((len(i),3)); nb=T.query_ball_point(o.P[i],h)
        for a,q in enumerate(nb):
            q=fi[np.array(q,int)] if len(q) else fi[[T.query(o.P[i[a]])[1]]]; w=s.area[q]*np.maximum((s.fn[q]*o.N[i[a]]).sum(1),0)**1.5*np.exp(-(np.linalg.norm(s.cen[q]-o.P[i[a]],axis=1)/h*1.3)**2); N[a]=(s.fn[q]*w[:,None]).sum(0) if w.sum()>0 else o.N[i[a]]
        s.N[i]=unit(N)
    def blend_edge(s):
        f=s.f; o=s.o; C,Z,N,T=o.front(f.x0,f.x0+WM,f.y0,f.y1,PPM,(s.lab==SKN)&(s.fn[:,2]>-.05)); ok=isskin(C)&~np.isnan(Z); sm=fill(C,ok,(9,22,60)); sm=cv2.GaussianBlur(sm,(0,0),5); t=ss(.013,.0015,f.D)*(np.abs(sm-f.skin).max(-1)<.16)*f.plain; t=cv2.GaussianBlur(t.astype(np.float32),(0,0),4)[...,None]; f.img=np.clip(f.img*(1-t)+sm*t,0,1)
    def join_face(s):
        "脸片边上的法线向原来的皮肤靠，看不出接缝"
        v,n,f,uv=s.f.mesh(); D=samp(s.f.D.astype(np.float32)[...,None],uv[:,0],uv[:,1])[:,0]; i=np.unique(s.o.F[(s.lab==SKN)&s.keep]); T=cKDTree(s.P[i]); d,q=T.query(v,k=4); w=1/(d+1e-4); m=unit((s.N[i][q]*w[...,None]).sum(1)); t=(ss(.012,.001,D)*(d[:,0]<.012)*.35)[:,None]; n=unit(n*(1-t)+m*t); 
        # 反过来：贴着脸片的旧皮肤顶点也向脸片靠
        Tv=cKDTree(v); d,q=Tv.query(s.P[i],k=5); w=1/(d+.0008); m2=unit((n[q]*w[...,None]).sum(1)); t2=(ss(.017,.004,d[:,0])*.95*((s.N[i]*m2).sum(1)>.2))[:,None]; s.N[i]=unit(s.N[i]*(1-t2)+m2*t2)
        # 脸片四周往里折一圈边，和旧皮肤之间不再漏缝
        E=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]; key=set(map(tuple,E.tolist())); be=np.array([e for e in key if (e[1],e[0]) not in key]); b=np.unique(be); re=-np.ones(len(v),int); re[b]=np.arange(len(b))+len(v); vb=v[b]-n[b]*.0034+np.array([0,0,-.0008])+(v[b][:,1:2]<s.chin+.007)*np.array([0,.0005,-.010]); v=np.r_[v,vb.astype(np.float32)]; n=np.r_[n,n[b]]; uv=np.r_[uv,uv[b]]; f=np.r_[f,np.c_[be[:,1],be[:,0],re[be[:,0]]],np.c_[be[:,1],re[be[:,0]],re[be[:,1]]]].astype(np.int32); return v.astype(np.float32),n.astype(np.float32),f,uv.astype(np.float32)
    def kill(s,m): s.keep&=~m
    def neckfix(s,yf,yb,hood,tee=None,ylow=.085,rn=.053,mi=0,src_lo=.16,txw=.046,rib=None,ribw=.0145,lining=True,teelow=None,vee=None):
        "脖子一圈重画：脖子 / 内搭 / 帽兜里子 三块，按位置分，边界平滑。yf/yb：内搭领口前、后高度；hood(c)：帽兜颜色判断"
        hq=np.nonzero(hood(s.col)&(s.area>1e-7))[0]; s.hoodfar=cKDTree(s.cen[hq]).query(s.cen)[0] if len(hq) else np.ones(len(s.cen)); o=s.o; ok,P,N,T=o.texel(mi); im=o.im[mi,'map'].reshape(-1,3); c=im[ok]; r,d=s.rad(P); zz=np.nonzero((P[:,1]>s.chin-ylow)&(P[:,1]<s.chin+.035)&(r<.165)&s.keep[T])[0]; p,x,n,t,rr,dd=P[zz],c[zz],N[zz],T[zz],r[zz],d[zz]; out=(n[:,[0,2]]*dd).sum(1)*.6+(s.fn[t][:,[0,2]]*dd).sum(1)*.4; cs=dd[:,1]; e=yf+(yb-yf)*(.5-.5*cs)**.8; ax=np.abs(p[:,0]-s.x0); nz=s.neck(p[:,1])[1]; nh=s.lab[t]!=HAIR
        hn=hood(s.col)[t]&(s.lab[t]==CLO); nk=nh&(out>-.10)&(rr<rn)&~(hn&((out<.45)|(np.abs(n[:,1])>.5)|(rr>rn*.86))); h0=hood(x)|(~isskin(x)&(luma(x)<.55)); und=nh&(((n[:,1]<-.35)&(rr<.13)&(p[:,1]>s.chin-.008)&(p[:,1]<s.chin+.02)&(p[:,2]>nz+.02))|((n[:,1]<-.25)&~h0&(p[:,1]>s.chin-.022)&(rr<.12)&(p[:,2]>nz-.02)&(out>-.5))|((p[:,1]>s.chin-.012)&(ax<.060)&(p[:,2]>nz+.040)&(out>.0)&(s.lab[t]==SKN)&~h0)|((s.lab[t]==SKN)&(p[:,1]>s.chin+.006)&(out>-.05)&~h0&(s.hoodfar[t]>.004)))
        fr=nh&~((vee is not None)&hn&(ax>(.020 if vee else 9)))&(cs>.25)&(ax<txw)&(p[:,1]<e)&(n[:,2]>-.3)&(rr<.13)&(p[:,1]>(teelow or s.chin-ylow)); h_=hood(x); vw=(vee[1]*np.clip((p[:,1]-vee[0])/(yf-vee[0]),0,1.05)+.002) if vee else None; fr=fr&(ax<vw) if vee else fr; odd=isskin(x)|ishair(x)
        K=np.full(len(p),3); K[(~h_)&(out<.10)&(rr<.10)&(p[:,1]<s.chin+.010)&nh]=2; K[(~h_)&isskin(x)&(p[:,1]<s.chin-.004)&nh]=2; K[h_&nh]=2; nearh=(s.hoodfar[t]<.007)&(s.lab[t]!=HAIR)&((p[:,2]<nz+.055)|(p[:,1]<s.chin-.010)); K[nearh&isskin(x)&(rr>rn+.014)&(p[:,1]<s.chin+.030)]=2; K[nearh&(s.lab[t]==CLO)&(~h_)&(rr>rn+.004)&(rr<.125)&(out<.25)&(p[:,1]>s.chin-.050)&(p[:,1]<s.chin+.03)&(isskin(x)|ishair(x))]=2; K[nk&(p[:,1]<e)]=1; K[fr]=1; K[nk&(p[:,1]>=e)]=0; K[und]=0
        if vee: K[nh&(K!=0)&((K!=1)|(rr>.046))&(luma(x)>.70)&(np.ptp(x,axis=1)<.16)&(p[:,2]>nz)&(ax>vw)&(p[:,1]>vee[0]-.01)&(rr<.13)]=2
        if not lining: K[K==2]=3
        if tee is None: K[K==1]=2 if lining else 3
        pr=s.soft(p,K,4,.0018,1.2,.06); k=pr.argmax(1); sec=np.sort(pr,1); f=np.clip((sec[:,-1]-sec[:,-2])/.22,0,1); f=f*f*(3-2*f)*.5+.5
        good=isskin(c)&(s.lab[T]==SKN)&(P[:,1]>s.chin-.01)&(P[:,1]<s.chin+.08); S_,_=vavg(P[good],c[good],np.ones(good.sum()),p,.014,2.); g=ss(e,e+.03,p[:,1])[:,None] if False else np.clip((p[:,1]-e)/.03,0,1)[:,None]; g=np.where((p[:,1]>s.chin-.02)[:,None],np.maximum(g,ss(s.chin-.02,s.chin-.006,p[:,1])[:,None]),g); S_=S_*(1-(1-g)*np.array([.09,.105,.12]))
        hs=h_&(k==2)
        if hs.sum()>50: Hd,_=vavg(p[hs],x[hs],np.ones(hs.sum()),p,.010,1.7); Hd=Hd*(1-.10*(out<0)+.05*(noise(p,300)-.5))[:,None]; Hx=np.where((h_&(np.abs(x-Hd).max(1)<.16))[:,None],x,Hd)
        else: Hx=x
        w=e-p[:,1]; Tx=np.tile(hx(tee),(len(p),1)) if tee else x
        if tee:
            if rib: Tx=mixc(Tx,hx(rib),ss(ribw+.0006,ribw-.0006,w)*(rr<.075))
            Tx=Tx*(1-.14*ss(.0012,.0,np.abs(w-ribw))-.10*ss(.0016,0,w))[:,None]
        sk3=(s.lab[t]==SKN)&(k==3)&isskin(x)&(p[:,1]<s.chin+.035); S3=x+(S_-x)*ss(.035,.010,p[:,1]-s.chin)[:,None]; x=np.where(sk3[:,None],S3,x)
        cand=np.stack([S_,Tx,Hx,x],1); i1=np.argsort(-pr,1); a=np.arange(len(p)); y=cand[a,i1[:,0]]*f[:,None]+cand[a,i1[:,1]]*(1-f)[:,None]; y=np.where((k==3)[:,None],x,y); c[zz]=y; im[ok]=c; m=o.im[mi,'normalMap'].reshape(-1,3); q=ok[zz[k<2]]; m[q]=[.5,.5,1]; s.pad(mi)
    def headlock(s,W,P):
        "眼睛以上固定跟头；下巴一带用原来皮肤的权重，和脖子接得上"
        i,w=W(P); D=np.zeros((len(P),len(s.r.names))); [np.add.at(D,(np.arange(len(P)),i[:,b]),w[:,b]) for b in range(4)]; t=ss(s.chin+.030,s.chin+.060,P[:,1])[:,None]; H=np.zeros_like(D); H[:,s.r.ix['Head']]=1; return s.r.top(D*(1-t)+H*t)
    def nearW(s,sel=None,all_=False):
        "跟着最近的旧表面走的权重"
        o=s.o; i=np.unique(o.F[s.keep if sel is None else (sel if all_ else s.keep&sel)]); T=cKDTree(o.P[i]); mp=np.array([s.r.ix.get(n,0) for n in o.names])
        def W(P):
            d,q=T.query(P,k=6); w=1/(d+.002)**2; D=np.zeros((len(P),len(s.r.names)))
            for a in range(6): j=i[q[:,a]]; [np.add.at(D,(np.arange(len(P)),mp[s.JI[j,b]]),s.JW[j,b]*w[:,a]) for b in range(4)]
            return s.r.top(D)
        return W
    def far(s,good,test,d=.004):
        "离「好的一边翻过来」的表面超过 d 米的三角形（多出来的碎片）"
        import trimesh; m=np.array([-1,1,1]); v=(s.o.P-[s.x0,0,0])*m+[s.x0,0,0]; i=np.nonzero(test)[0]; q=trimesh.proximity.closest_point(trimesh.Trimesh(v,s.o.F[good][:,::-1],process=False),s.cen[i])[1]; r=np.zeros(len(s.cen),bool); r[i[q>d]]=1; return r
    def mirror(s,good,bad,name='mir'):
        "坏的一边拆掉，用好的一边翻过来补（贴图共用）"
        o=s.o; F=o.F[good&s.keep]; u,ix=np.unique(F,return_inverse=True); f=ix.reshape(-1,3)[:,::-1]; m=lambda A:A*np.array([-1,1,1]); v=m(s.P[u]-[s.x0,0,0])+[s.x0,0,0]; sw=lambda n:n.replace('Left','#').replace('Right','Left').replace('#','Right'); s.kill(bad); s.mir=getattr(s,'mir',[]); s.mir.append((name+str(len(s.mir)),v,m(s.N[u]),f,o.U[u],[sw(n) for n in o.names],s.JI[u],s.JW[u]))
    def topo(s,x,y,side='F',ppm=1500,keep=None,up=0.):
        "正面 / 背面投影取表面高度：返回函数 (x,y)→(点, 法线)"
        o=s.o; RT=dict(F=np.eye(3),B=np.diag([-1,1,-1]),L=np.array([[0,0,-1],[0,1,0],[1,0,0]]),R=np.array([[0,0,1],[0,1,0],[-1,0,0]]))[side].astype(float); x0,x1,y0,y1=min(x),max(x),min(y),max(y); K=s.keep if keep is None else s.keep&keep; P0=o.P; o.P=(s.P@RT.T).astype(np.float32); C,Z,N,T=o.front(x0,x1,y0,y1,ppm,K); o.P=P0; ok=~np.isnan(Z); z=fill(np.nan_to_num(Z).astype(np.float32),ok,(6,20,60)); z=cv2.dilate(z,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(up*ppm)+1,)*2)) if up else z; zr=np.where(ok,np.nan_to_num(Z),-9); z=cv2.GaussianBlur(z,(0,0),ppm*(.0022+up*.6)); z=z+(max(0,min(.008,float(np.percentile((zr-z)[ok],99.95))))+.0003 if up else 0); gy,gx=np.gradient(z,1/ppm)
        def f(X,Y,h=0.):
            X,Y=np.asarray(X,float),np.asarray(Y,float); u,v=(X-x0)/(x1-x0),(y1-Y)/(y1-y0); g=lambda A:samp(A.astype(np.float32)[...,None],u,v)[:,0]; n=unit(np.c_[-g(gx),g(gy),np.ones(len(X))]); p=np.c_[X,Y,g(z)]+n*np.broadcast_to(h,X.shape)[:,None]; 
            return p@RT,n@RT
        return f
    def decal(s,draw,shape,cx,cy,size,side='F',lift=.0012,rim=.0010,rings=7,dens=1.6,rough=.85,keep=None):
        "补一枚清楚的图案：shape(角度)→半径比例；draw(画布) 以 [-1,1] 画"
        S_=512; sf,c=surf(S_,S_); c.scale(S_/2,-S_/2); c.translate(1,-1); draw(c); im=arr(sf); n=72; a=np.arange(n)/n*2*np.pi; r=np.linspace(0,1,rings+1)[1:]; R=shape(a); X=np.r_[0,(r[:,None]*R*np.cos(a)).ravel()]; Y=np.r_[0,(r[:,None]*R*np.sin(a)).ravel()]; m=size*1.3; f=getattr(s,'over',None) or s.topo((cx-m,cx+m),(cy-m,cy+m),side,1500,keep,up=.0045); h=np.r_[lift,np.repeat(np.where(np.arange(rings)==rings-1,rim,lift),n)]; p,nn=f(cx+X*size,cy+Y*size,h)
        F=[[0,1+(j+1)%n,1+j][::-1] for j in range(n)]; 
        for i in range(rings-1): q=1+i*n+np.arange(n); q2=1+i*n+(np.arange(n)+1)%n; F+=np.stack([q,q+n,q2+n],-1).tolist()+np.stack([q,q2+n,q2],-1).tolist()
        F=fixw(p.astype(np.float32),np.array(F,np.int32),nn); st=np.c_[X*.5+.5,.5-Y*.5]
        i,w=s.nearW(keep)(p[:1]); i2,w2=s.nearW(keep)(p); D=np.zeros((len(p),len(s.r.names))); [np.add.at(D,(np.arange(len(p)),i2[:,b]),w2[:,b]) for b in range(4)]; D=D.mean(0,keepdims=True); one=s.r.top(D); Wd=lambda P:(np.repeat(one[0],len(P),0),np.repeat(one[1],len(P),0))
        if getattr(s,'over',None): Wd=s.overW
        else: s.flatten(cx,cy,size*1.06,f,keep,side,one)
        s.add(part('decal',(p.astype(np.float32),nn.astype(np.float32),F,st),lambda q:(samp(im,q.st[:,0],q.st[:,1])[:,:3],rough),Wd,dens=dens,ao=.35,cast=False))
    def flatten(s,cx,cy,R,f,keep,side,one):
        "图案底下的旧表面压平，权重统一，动起来也不会顶穿"
        o=s.o; vs=np.unique(o.F[s.keep if keep is None else s.keep&keep]); P=s.P[vs]; d=np.hypot(P[:,0]-cx,P[:,1]-cy); k=d<R*1.35
        if side!='F': return
        vs,P,d=vs[k],P[k],d[k]; q,n=f(P[:,0],P[:,1]); k=np.abs(q[:,2]-P[:,2])<.030; vs,P,d,q=vs[k],P[k],d[k],q[k]; t=ss(R*1.35,R,d); z=np.minimum(P[:,2],q[:,2]-.0012); s.P[vs,2]=P[:,2]*(1-t)+z*t; mp=[o.names.index(s.r.names[j]) for j in one[0][0]]; a=t>.5; s.JI[vs[a]]=mp; s.JW[vs[a]]=one[1][0]
    def ribbon(s,P,w,th,paintf,side='F',n=40,lift=.0006,dens=1.,keep=None,name='ribbon',mir=False):
        "贴着衣服走的一条带子（拉链、滚边）"
        P=cat(np.c_[np.asarray(P,float),np.zeros(len(P))],n)[:,:2]; f=getattr(s,'over',None) or s.topo((P[:,0].min()-.02,P[:,0].max()+.02),(P[:,1].min()-.02,P[:,1].max()+.02),side,1500,keep,up=.002); p,nn=f(P[:,0],P[:,1],lift); p=np.c_[[np.convolve(np.pad(p[:,i],2,'edge'),np.ones(5)/5,'valid') for i in range(3)]].T; s.add(part(name,sweep(p,np.array([[-1,-.6],[-1,.5],[-.6,1],[.6,1],[1,.5],[1,-.6]],float),w/2,th,nn),paintf,s.overW if getattr(s,'over',None) else s.nearW(keep),dens=dens,ao=.5,cast=False))
        if mir: # 右边用左边翻过来
            q=s.extra[-1]; W0=q['W']; sw=np.array([s.r.ix[n_.replace('Left','#').replace('Right','Left').replace('#','Right')] for n_ in s.r.names]); fl=lambda A:np.c_[2*s.x0-A[:,0],A[:,1:]].astype(np.float32); q['v']=fl(q['v']); q['n']=(q['n']*np.array([-1,1,1])).astype(np.float32); q['f']=q['f'][:,::-1].copy(); q['W']=lambda P_:(lambda a:(sw[a[0]],a[1]))(W0(fl(P_)))
    def refill(s,mask,src,mi=0,h=.008,flat=True,var=.06,extra=None):
        "mask 里的像素改成附近 src 像素的颜色（清掉旧图案、串色、污点）；mask/src: fn(P,N,c,L)→布尔"
        o=s.o; ok,P,N,T=o.texel(mi); im=o.im[mi,'map'].reshape(-1,3); c=im[ok]; L=s.lab[T]; m=np.asarray(mask(P,N,c,L),bool); q=np.asarray(src(P,N,c,L),bool)&~m
        if not m.any() or not q.any(): print('  refill 空',s.id,m.sum(),q.sum()); return
        lo,hi=P[m].min(0)-.008,P[m].max(0)+.008; b=np.nonzero(((P>lo)&(P<hi)).all(1))[0]; hs=max(.0016,float((np.prod(hi-lo)/2.5e7)**(1/3))); w=m[b].astype(float)
        if hs<.0045: t=np.stack([w,1-w,0*w],1); v,_=vavg(P[b],t,np.ones(len(b)),P[b],hs,1.15); w=np.where(m[b],np.maximum(ss(.30,.62,v[:,0]),.0),ss(.42,.72,v[:,0])); w=np.where(m[b]&(v[:,0]<.62)&~q[b],np.maximum(w,.85),w)
        k_=w>.003; b,w=b[k_],w[k_]; a,_=vavg(P[q],c[q],np.ones(q.sum()),P[b],h,1.6); c[b]=c[b]*(1-w)[:,None]+(a*(1+var*(noise(P[b],300)-.5))[:,None])*w[:,None]; im[ok]=c
        if flat: n=o.im[mi,'normalMap'].reshape(-1,3); x=n[ok]; x[m]=x[m]*.12+np.array([.5,.5,1])*.88; n[ok]=x
        s.pad(mi)
    def regroup(s,pal,reg,mi=0,h=.0022,det=.8,tau=.10,flatten=0.):
        "把区域里的颜色归到几种布料色，边界重新切干净。pal=[(r,g,b)|hex...]"
        o=s.o; ok,P,N,T=o.texel(mi); im=o.im[mi,'map'].reshape(-1,3); c=im[ok]; m=np.nonzero(np.asarray(reg(P,N,c,s.lab[T]),bool))[0]; p,x=P[m],c[m]; M=np.array([hx(q) if isinstance(q,str) else q for q in pal],float); 
        for _ in range(4): d=np.stack([np.linalg.norm((x-q)*[1,1,1],axis=1) for q in M],1); k=d.argmin(1); M=np.array([np.median(x[k==i],0)*.6+M[i]*.4 if (k==i).sum()>200 else M[i] for i in range(len(M))])
        d=np.stack([np.linalg.norm(x-q,axis=1) for q in M],1); w=np.exp(-(d-d.min(1,keepdims=True))/tau); w/=w.sum(1,keepdims=True); K=len(M); pr=np.zeros((len(p),K))
        for i in range(0,K,3): t=np.zeros((len(p),3)); t[:,:min(3,K-i)]=w[:,i:i+3]; a,_=vavg(p,t,np.ones(len(p)),p,h,1.1); pr[:,i:i+3]=a[:,:min(3,K-i)]
        k2=pr.argmax(1); od=np.argsort(-pr,1); a_=np.arange(len(p)); f2=np.clip((pr[a_,od[:,0]]-pr[a_,od[:,1]])/.30,0,1); f2=(f2*f2*(3-2*f2)*.5+.5) if K>1 else np.ones(len(p)); y=np.zeros_like(x); W_=np.zeros(len(p))
        for i in range(K):
            wi=np.where(od[:,0]==i,f2,np.where(od[:,1]==i,1-f2,0) if K>1 else 0); q=wi>.002; good=(k2==i)&(k==i)&(d[:,i]<.22)
            if good.sum()<50 or not q.any(): continue
            a,_=vavg(p[good],x[good],np.ones(good.sum()),p[q],.007,1.6); dt=(x[q]-a)*(k[q]==i)[:,None]; dt=dt*np.minimum(1,.10/np.maximum(np.abs(dt).max(1),1e-6))[:,None]; y[q]+=((a*(1-flatten)+M[i]*flatten)+dt*det)*wi[q][:,None]; W_[q]+=wi[q]
        g_=W_>.3; y=np.where(g_[:,None],y/np.maximum(W_,1e-6)[:,None],x); c[m]=y; im[ok]=c; s.pad(mi); return M
    def eyekill(s,k=1.6,dz=.02):
        "眼睛周围残留的旧睫毛碎片"
        P,c=s.cen,s.col; e=np.minimum(s.f.ell(s.c['eL'],k),s.f.ell(s.c['eR'],k)); u,v=s.f.px(P[:,0],P[:,1]); iu,iv=np.clip(u.astype(int),0,SZ-1),np.clip(v.astype(int),0,SZ-1); s.kill((u>0)&(u<SZ)&(v>0)&(v<SZ)&(e[iv,iu]<1)&(np.abs(P[:,2]-s.f.Zs[iv,iu])<dz)&~isskin(c)&((s.f.D[iv,iu]>.0005)|(e[iv,iu]*k<1.30)))
    def overlap(s,mi=0):
        "两块面共用同一块贴图的地方：颜色按大的那块面来"
        o=s.o; t=o.tex; ok,P,N,T=o.texel(mi); fi=np.nonzero(o.mat==mi)[0][::-1]; f=np.ascontiguousarray(o.F[fi]); tri=np.zeros(t*t,np.int32); bc=np.zeros((t*t,3),np.float32); L.raster(fp(np.ascontiguousarray(o.U)),ip(f),ctypes.c_long(len(f)),t,ip(tri),fp(bc)); T2=fi[tri[ok]]; P2=(s.P[o.F[T2]]*bc[ok][:,:,None]).sum(1); im=o.im[mi,'map'].reshape(-1,3); c=im[ok]; bad=(T2!=T)&(np.linalg.norm(P2-P,axis=1)>.012); w=bad&s.keep[T2]&((s.area[T2]>s.area[T])|~s.keep[T]); g=~bad&s.keep[T]
        if w.sum()<5: return
        a,_=vavg(P[g],c[g],np.ones(g.sum()),P2[w],.004,1.3); c[w]=a; im[ok]=c; n=o.im[mi,'normalMap'].reshape(-1,3); n[ok[w]]=[.5,.5,1]; print('  重叠贴图',s.id,int(w.sum()),flush=True)
    def hidden(s,x0,x1,y0,y1,col,side='B',gap=.004):
        "被背包盖住的衣服面拆掉（动起来会从背包里戳出来）"
        o=s.o; sg=-1 if side=='B' else 1; C,Z,N,T=o.front(x0,x1,y0,y1,1500,s.keep,sgn=sg); P=s.cen; k=np.nonzero(s.keep&(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1)&(P[:,2]*sg>0)&col(s.col))[0]; H,W=Z.shape; u=((P[k,0]-x0)*1500 if sg>0 else (x1-P[k,0])*1500).astype(int).clip(0,W-1); v=((y1-P[k,1])*1500).astype(int).clip(0,H-1); z=Z[v,u]; q=k[(z-P[k,2]*sg)>gap]; s.keep[q]=0; print('  藏在里面',s.id,len(q),flush=True)
    def armfix(s,xmin,y0,y1,z0,z1,lo=.3,hi=.5):
        "袖子上有几个顶点没绑到手臂，垂手时被扯成尖角：改用旁边袖子的权重"
        o=s.o; arm=np.array([('Arm' in k) or ('Hand' in k) for k in o.names]); w=(s.JW*arm[s.JI]).sum(1); P=o.P; a=np.abs(P[:,0]-s.x0); box=(a>xmin)&(a<.30)&(P[:,1]>y0)&(P[:,1]<y1)&(P[:,2]>z0)&(P[:,2]<z1); b=np.nonzero(box&(w<lo))[0]; g=np.nonzero((a>xmin-.01)&(a<.32)&(P[:,1]>y0-.02)&(P[:,1]<y1+.02)&(w>hi))[0]
        if len(b)==0 or len(g)==0: return
        q=cKDTree(P[g]).query(P[b])[1]; s.JI[b]=s.JI[g[q]]; s.JW[b]=s.JW[g[q]]; print('  袖子补绑',s.id,len(b),flush=True)
    def relax(s,m,it=3,lam=.5,pinb=True):
        "把一片面抹顺（拉普拉斯），边界不动"
        o=s.o; F=o.F[m&s.keep]; _,w=np.unique(np.round(s.P/2e-4).astype(np.int64),axis=0,return_inverse=True); w=w.reshape(-1); n=w.max()+1; G=w[F]; Q=np.zeros((n,3)); Q[w]=s.P; E=np.r_[G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]]; fix=np.zeros(n,bool)
        if pinb: a=w[o.F[~m&s.keep]].ravel(); fix[np.unique(a)]=1
        cnt=np.bincount(np.r_[E[:,0],E[:,1]],minlength=n)
        for k in range(it*2):
            A_=np.stack([np.bincount(np.r_[E[:,0],E[:,1]],np.r_[Q[E[:,1],c],Q[E[:,0],c]],n) for c in range(3)],1)/np.maximum(cnt,1)[:,None]; l_=lam if k%2==0 else -lam*.98; mv=(cnt>0)&~fix; Q[mv]+=(A_[mv]-Q[mv])*l_
        v=np.unique(F); s.P[v]=Q[w[v]]; o.P=s.P; f=o.F[m]; fn=np.cross(s.P[f[:,1]]-s.P[f[:,0]],s.P[f[:,2]]-s.P[f[:,0]]); acc=np.zeros((n,3)); [np.add.at(acc,w[f[:,c]],fn) for c in range(3)]; nn=unit(acc[w[v]]); ok_=(nn*s.N[v]).sum(1)>.2; s.N[v[ok_]]=nn[ok_]
    def solid(s,box,col,mi=0,soft=.0012,rough=None,keepl=.35,skip=None):
        "一块盒子里的贴图涂成一种颜色（扣子之类），留一点原来的明暗。box=(x0,x1,y0,y1,z0,z1)，x 相对中线"
        c0=hx(col); 
        def f(P,N,c): q=P-[s.x0,0,0]; d=np.min([q[:,0]-box[0],box[1]-q[:,0],q[:,1]-box[2],box[3]-q[:,1],q[:,2]-box[4],box[5]-q[:,2]],0); m=ss(-soft,soft,d)*(1 if skip is None else ~skip(c)); l=luma(c); k=m>.5; ml=np.median(l[k]) if k.any() else .3; return m,c0*(1+keepl*np.clip(l/max(ml,.05)-1,-.6,.6))[:,None]
        s.paint(f,mi)
    def two(s,box,isA,srcA,srcB,mi=0,h=.0042,sg=1.7):
        "一块地方只分两种颜色：先按原来的面分，再在三维里抹圆分界线"
        o=s.o; ok,P,N,T=o.texel(mi); im=o.im[mi,'map'].reshape(-1,3); c=im[ok]; b=np.nonzero(box(P,N,c,T))[0]; A=isA(P,N,c,T); t=np.stack([A[b],~A[b],0*b],1).astype(float); v,_=vavg(P[b],t,np.ones(len(b)),P[b],h,sg); w=ss(.40,.60,v[:,0])[:,None]; q1,q2=np.nonzero(srcA(P,N,c,T))[0],np.nonzero(srcB(P,N,c,T))[0]; a1,_=vavg(P[q1],c[q1],np.ones(len(q1)),P[b],.010,1.7); a2,_=vavg(P[q2],c[q2],np.ones(len(q2)),P[b],.010,1.7); c[b]=(a1*w+a2*(1-w))*(1+.05*(noise(P[b],300)-.5))[:,None]; im[ok]=c; n=o.im[mi,'normalMap'].reshape(-1,3); x=n[ok[b]]; n[ok[b]]=x*.3+np.array([.5,.5,1])*.7; s.pad(mi)
    def panel(s,x,y,fit,skip=None,loose=0.,deg=4,col=None,lift=.0006,edge=-.0018,name='panel',nx=25,ny=25,dz=.014,shrink=.004,rough=.88,W=None):
        "前胸一块坑坑洼洼的布：用周围好的面拟合一张平滑曲面整片换掉。返回 f(x,y,h)→(点,法线)，图案和绳子可以直接贴在上面"
        P=s.cen; X=P[:,0]-s.x0; k=s.keep&(fit)&(s.fn[:,2]>.25)&(X>x[0]-.022)&(X<x[1]+.022)&(P[:,1]>y[0]-.022)&(P[:,1]<y[1]+.022); cx,cy=sum(x)/2,sum(y)/2; sx,sy=(x[1]-x[0])/2,(y[1]-y[0])/2; B=lambda a,b:np.stack([((a-cx)/sx)**i*((b-cy)/sy)**j for i in range(deg+1) for j in range(deg+1-i)],1); z=P[:,2]; w=np.sqrt(s.area)*k; q=np.nonzero(k)[0]; q=q[z[q]>np.median(z[q])-.05]
        for it in range(8): c=np.linalg.lstsq(B(X[q],P[q,1])*w[q,None],z[q]*w[q],rcond=None)[0]; r=z[q]-B(X[q],P[q,1])@c; q2=q[np.abs(r)<max(.0028,.02*.6**it)]; q=q2 if len(q2)>60 else q
        zf=lambda a,b:B(a,b)@c
        def f(a,b,h=0.):
            a,b=np.asarray(a,float)-s.x0,np.asarray(b,float); e=1e-4; n=unit(np.c_[-(zf(a+e,b)-zf(a-e,b))/(2*e),-(zf(a,b+e)-zf(a,b-e))/(2*e),np.ones(len(a))]); return np.c_[a+s.x0,b,zf(a,b)+lift]+n*np.broadcast_to(h,a.shape)[:,None],n
        v_=s.P[s.o.F]; ins=((v_[:,:,0]-s.x0>x[0]+shrink)&(v_[:,:,0]-s.x0<x[1]-shrink)&(v_[:,:,1]>y[0]+shrink)&(v_[:,:,1]<y[1]-shrink)).all(1)&(X>x[0]+shrink)&(X<x[1]-shrink)&(P[:,1]>y[0]+shrink)&(P[:,1]<y[1]-shrink)&(z>zf(X,P[:,1])-dz)&(z<zf(X,P[:,1])+.02); tch=(X>x[0]-.001)&(X<x[1]+.001)&(P[:,1]>y[0]+shrink)&(P[:,1]<y[1]-.010)&(np.abs(z-zf(X,P[:,1]))<.03)&(z>zf(X,P[:,1])+.0010); ins|=(tch if loose else False); ins&=True if skip is None else ~skip; 
        if col is None: ok,P_,N_,T_=s.o.texel(0); m=ins[T_]|np.isin(T_,q); col=np.median(s.o.im[0,'map'].reshape(-1,3)[ok[m]],0)
        s.kill(ins); s0=s.nearW(k,all_=True); a,b=np.linspace(-1,1,nx),np.linspace(-1,1,ny); A,Bb=np.meshgrid(a,b); d=1-np.maximum(np.abs(A),np.abs(Bb)); h=edge+(0-edge)*ss(0,.16,d); p,n=f(s.x0+cx+A.ravel()*sx,cy+Bb.ravel()*sy,h.ravel()); G=p.reshape(ny,nx,3); v,nv,F,st=_grid(G[::-1],False); 
        if (nv*n.reshape(ny,nx,3)[::-1].reshape(-1,3)).sum(1).mean()<0: F=F[:,::-1].copy(); nv=-nv
        c0=hx(col) if isinstance(col,str) else np.asarray(col); ok,P_,N_,T_=s.o.texel(0); cc=s.o.im[0,'map'].reshape(-1,3)[ok]; m=np.isin(T_,q)&(np.linalg.norm(cc-c0,axis=1)<.30); Pq,cq=P_[m],cc[m]; 
        vs=np.unique(s.o.F[q]); mp=np.array([s.r.ix.get(n_,0) for n_ in s.o.names]); D_=np.zeros((len(vs),len(s.r.names))); [np.add.at(D_,(np.arange(len(vs)),mp[s.JI[vs,b_]]),s.JW[vs,b_]) for b_ in range(4)]; Q2=lambda P_:(lambda a_,b_:np.stack([1+0*a_,a_,b_,a_*a_,b_*b_],1))((P_[:,0]-s.x0-cx)/sx,(P_[:,1]-cy)/sy); D_[:,np.argsort(-D_.sum(0))[3:]]=0; D_/=np.maximum(D_.sum(1,keepdims=True),1e-6); cw=np.linalg.lstsq(Q2(s.P[vs]),D_,rcond=None)[0]; s.overW=W or (lambda P_:s.r.top(np.maximum(Q2(P_)@cw,0)))
        def pf(Q): a_,w_=vavg(Pq,cq,np.ones(len(Pq)),Q.P,.009,1.6); return a_*(1+.05*(noise(Q.P,300)-.5))[:,None],rough
        s.add(part(name,(v,n.reshape(ny,nx,3)[::-1].reshape(-1,3).astype(np.float32),F,st),pf,s.overW,dens=1.,ao=0.,cast=False)); print('  换一片',s.id,name,int(ins.sum()),'留用',len(q),flush=True); return f
    def duo(s,box,isA,colA,srcB=None,mi=0,h=.0036,sg=1.5,keepl=.45,wB=True,flat=.7):
        "box 里 isA 的那部分统一成 colA（只留一点明暗），分界线抹圆；线外紧挨着的脏边用 srcB 的颜色补"
        o=s.o; ok,P,N,T=o.texel(mi); im=o.im[mi,'map'].reshape(-1,3); c=im[ok]; b=np.nonzero(box(P,N,c,T)&s.keep[T])[0]
        if len(b)<50: print('  duo 空',s.id,len(b)); return
        A=isA(P,N,c,T); t=np.stack([A[b],~A[b],0*b],1).astype(float); v,_=vavg(P[b],t,np.ones(len(b)),P[b],h,sg); w=ss(.40,.60,v[:,0])[:,None]; l=luma(c); g=A&box(P,N,c,T); L_,_=vavg(P[g],np.repeat(l[g][:,None],3,1),np.ones(g.sum()),P[b],.006,1.5); m_=np.median(l[g]); q=hx(colA)*(1+keepl*np.clip(L_[:,:1]/max(m_,.05)-1,-.5,.45)); r=c[b]
        if srcB is not None:
            k=np.nonzero(srcB(P,N,c,T)&~A)[0]; B_,_=vavg(P[k],c[k],np.ones(len(k)),P[b],.008,1.6); bad=(~srcB(P,N,c,T)[b])|(v[:,0]>.12); r=np.where(bad[:,None],B_,r)
        c[b]=(q*w+r*(1-w))*(1+.04*(noise(P[b],300)-.5))[:,None]; im[ok]=c; n=o.im[mi,'normalMap'].reshape(-1,3); x=n[ok[b]]; e=(np.maximum(w,ss(.05,.2,v[:,0])[:,None])*flat); n[ok[b]]=x*(1-e)+np.array([.5,.5,1])*e; s.pad(mi)
    def iron(s,cx,cy,R,side='F',zlim=.03):
        "把一小块坑、包熨平：用周围的面补出平滑曲面"
        o=s.o; sg=-1 if side=='B' else 1; hit=(np.hypot((s.cen[:,0]-cx),s.cen[:,1]-cy)<R*1.05)&(s.fn[:,2]*sg>-.5)&(s.cen[:,2]*sg>0); zr=np.median(s.cen[hit,2]*sg); hit&=np.abs(s.cen[:,2]*sg-zr)<.03; m=R*2.2; X=(cx*sg-m,cx*sg+m); f=s.topo(X,(cy-m,cy+m),side,1500,~hit&(s.lab!=HAIR)&(np.abs(s.cen[:,2]*sg-zr)<.045)&(s.fn[:,2]*sg>.1)); vs=np.unique(o.F[hit&s.keep&(s.lab!=HAIR)]); P=s.P[vs]; d=np.hypot(P[:,0]-cx,P[:,1]-cy); q,n=f(P[:,0]*sg,P[:,1]); k=np.abs(q[:,2]-P[:,2])<zlim; t=(ss(R,R*.72,d)*k)[:,None]; s.P[vs]=P*(1-t)+q*t; s.N[vs]=unit(s.N[vs]*(1-t)+n*t); o.P=s.P
    def holes(s):
        "拆掉碎片以后脸边上露出的洞：把脸片长过去盖住"
        f=s.f; C,Z,N,T=s.o.front(f.x0,f.x0+WM,f.y0,f.y1,PPM,s.keep); K=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)); sl=np.hypot(*np.gradient(cv2.GaussianBlur(f.Zs,(0,0),6),1/PPM)); h=(np.isnan(Z)|(Z<f.Zs-.0075))&~f.M&(f.Y>s.chin+f.c.get('ylo',-.003)+.001)&(sl<5.5); n,l,st,_=cv2.connectedComponentsWithStats(h.astype(np.uint8)); near=cv2.dilate(f.M.astype(np.uint8),K(25))>0; add=np.zeros_like(f.M)
        for i in range(1,n):
            q=l==i
            if 12<st[i,4]<26000 and (q&near).any() and (q&near).sum()>.10*st[i,4]: add|=q
        if add.any(): a=cv2.dilate(add.astype(np.uint8),K(33))>0; M=cv2.morphologyEx((f.M|(a&(sl<5.5))).astype(np.uint8),cv2.MORPH_CLOSE,K(15))>0; M&=f.Y>s.chin+f.c.get('ylo',-.003); f.M=M; f.D=cv2.distanceTransform(M.astype(np.uint8),cv2.DIST_L2,5)/PPM; f.Zp=f.Zs+.0004-.0016*ss(.0035,.0,f.D); print('  补洞',s.id,int(add.sum()),flush=True)
    def browkill(s,dz=.013,w=2.6):
        "旧模型凸起来的眉毛拆掉（新眉毛画在脸片上）"
        bm=np.zeros((SZ,SZ),np.uint8); P=s.cen
        for b in('bL','bR'):
            if b in s.c: Q_=np.array(s.c[b])*[.01,1]; q=cat(np.c_[Q_,Q_[:,:1]*0],24)[:,:2]; X_,Y_=s.f.px(q[:,0],q[:,1]); cv2.polylines(bm,[np.c_[X_,Y_].round().astype(np.int32)],False,1,int(s.c['bw']*.001*2*w*PPM))
        u,v=s.f.px(P[:,0],P[:,1]); iu,iv=np.clip(u.astype(int),0,SZ-1),np.clip(v.astype(int),0,SZ-1); d=P[:,2]-s.f.Zs[iv,iu]; k=(u>0)&(u<SZ)&(v>0)&(v<SZ)&(bm[iv,iu]>0)&(d<dz)&(d>-.012)&s.keep; r,A=s.comps(k); print('  眉',s.id,int(k.sum()),flush=True); s.kill(k)
    def stains(s): s.kill(s.stain&(s.lab!=SKN)); s.kill(s.flap)
    def cheeks(s,top=None):
        "脸片下半部分外面贴着的杂片（男孩脸上没有垂下来的头发）"
        P,c=s.cen,s.col; u,v=s.f.px(P[:,0],P[:,1]); iu,iv=np.clip(u.astype(int),0,SZ-1),np.clip(v.astype(int),0,SZ-1); inb=(u>0)&(u<SZ)&(v>0)&(v<SZ); s.kill(inb&(s.f.D[iv,iu]>.0005)&(P[:,1]<(top or s.c['eL'][1]-.018))&(np.abs(P[:,2]-s.f.Zs[iv,iu])<.02)&(s.lab!=SKN)&(P[:,1]>s.chin+.014))
    def add(s,*p): s.extra+=p
    def unify_skin(s,tgt=(.945,.645,.520),k=.65):
        "八个人肤色往同一个基准靠；手臂再对到自己的脸"
        g=(np.array(tgt)/np.asarray(s.f.skinm))**k; fin=np.asarray(s.f.skinm)*g; F=s.f.img; m=isskin(F).astype(np.float32); m=cv2.GaussianBlur(m,(0,0),1.5)[...,None]; s.f.img=np.clip(F*(1+(g-1)*m),0,1).astype(F.dtype); o=s.o; ga=g
        for (mi,kk),im in o.im.items():
            if kk!='map': continue
            ok,P,N,T=o.texel(mi); q=im.reshape(-1,3); c=q[ok]; hx_=s.r.j['LeftHand'][0]-s.x0; a0_=hx_-.02 if s.id=='jiaxun' else .30; m=isskin(c)&(s.lab[T]==SKN)&~((s.id=='jiaxun')&(np.abs(P[:,0]-s.x0)>.16)&(np.abs(P[:,0]-s.x0)<a0_-.01)); ax=np.abs(P[:,0]-s.x0); a=m&(ax>a0_)&(P[:,1]>.5)
            if a.sum()>500: ga=np.clip((fin/np.median(c[a],0))**.85,.94,1.06)
            t=ss(a0_-.06,a0_+.02,ax)[:,None]*(P[:,1]>.5)[:,None]; c[m]=np.clip(c*(g*(1-t)+ga*t),0,1)[m]; q[ok]=c
        for p in s.extra:
            if p['mat']=='skin': p['paint']=(lambda pf,h:(lambda q:(lambda r:(np.clip(r[0]*h,0,1),r[1]))(pf(q))))(p['paint'],ga if p['name']=='wrist' else g)
        print('  肤色',s.id,g.round(2),np.round(ga,2),flush=True)
    def save(s,tex_extra=1024,rays=32):
        s.stains(); s.holes(); s.overlap(); import handfix; handfix.fix(s); s.unify_skin()
        D=f'{BK}/{s.id}'; os.makedirs(D,exist_ok=True); [os.remove(f'{D}/{f}') for f in os.listdir(D) if not os.path.isdir(f'{D}/{f}')]; o=s.o; w=lambda n,a,t:np.ascontiguousarray(np.asarray(a,t)).tofile(f'{D}/{n}.bin'); v,n,f,uv=s.join_face()
        # 脸片边上往里往外垫一圈皮肤：脸片和原来脸颊之间的细缝后面不再漏出黑底
        e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); e0=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); _,iv,ct=np.unique(e,axis=0,return_inverse=True,return_counts=True); E=e0[ct[iv.ravel()]==1]; bi=np.unique(E); re=np.full(len(v),-1); re[bi]=np.arange(len(bi)); tn=np.zeros((len(v),3)); d_=unit(v[E[:,1]]-v[E[:,0]]); o_=np.cross(d_,n[E[:,0]]); np.add.at(tn,E[:,0],o_); np.add.at(tn,E[:,1],o_); tn=unit(tn+1e-9); sk_=(v[bi]+tn[bi]*.0075-n[bi]*.0032).astype(np.float32); nv0=len(v); q0,q1=E[:,0],E[:,1]; r0,r1=nv0+re[q0],nv0+re[q1]; v=np.vstack([v,sk_]).astype(np.float32); n=np.vstack([n,n[bi]]).astype(np.float32); uv=np.vstack([uv,uv[bi]]).astype(np.float32); f=np.vstack([f,np.c_[q0,r0,r1],np.c_[q0,r1,q1]]).astype(np.int32)
        w('P',s.P,np.float32); w('N',s.N,np.float32); w('JW',s.JW,np.float32); w('JI',s.JI,np.uint16); w('keep',s.keep,np.uint8)
        for (mi,k),im in o.im.items(): cv2.imwrite(f"{D}/tex_{mi}_{dict(map='color',normalMap='normal',roughnessMap='orm')[k]}.png",(np.clip(im if k=='map' else cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA),0,1)[...,::-1]*255+.5).astype(np.uint8))
        F_=s.f; cv2.imwrite(f'{D}/face_color.png',(F_.img[...,::-1]*255+.5).astype(np.uint8)); q=np.stack([np.zeros((SZ,SZ)),F_.rough,np.ones((SZ,SZ))],-1); cv2.imwrite(f'{D}/face_orm.png',(cv2.resize(q,(512,512),interpolation=cv2.INTER_AREA)*255).astype(np.uint8))
        def dump(name,mat,v,n,f,uv,names,ji,jw,m0=None):
            for k,a,t in(('pos',v,np.float32),('nor',n,np.float32),('uv',uv,np.float32),('ji',ji,np.uint16),('jw',jw,np.float32),('idx',f,np.uint32)): w(f'{name}_{k}',a,t)
            if m0 is not None: w(f'{name}_m0',m0,np.float32)
            s.opt['parts'].append(dict(name=name,mat=mat,names=names,morph=m0 is not None))
        Wf=s.nearW(s.lab==SKN,all_=True); hb=s.r.ix['Head']; jw=lambda P_:(lambda a:a)(s.headlock(Wf,P_)); a_,b_=jw(v); dump('face','face',v,n,f,uv,s.r.names,a_,b_); L=s.f.lids(); a_,b_=jw(L[4]); dump('lids','face',L[0],L[1],L[2],L[3],s.r.names,a_,b_,m0=L[4]-L[0])
        if s.extra:
            k_=s.keep; build(s.id,s.extra,f'{D}/x',tex=tex_extra,rays=rays,log=False,occ=(o.P[o.F[k_]])); X=f'{D}/x/'; meta=json.load(open(X+'meta.json'))
            for t in('color','normal','orm'): os.replace(f'{X}{t}.png',f'{D}/extra_{t}.png')
            for q in meta['mesh']:
                R=lambda n_,t:np.fromfile(f"{X}{q['name']}_{n_}.bin",t); dump('x'+q['name'],'extra',R('pos',np.float32).reshape(-1,3),R('nor',np.float32),R('idx',np.uint32),R('uv',np.float32),s.r.names,R('ji',np.uint16),R('jw',np.float32))
        for a in getattr(s,'mir',[]): dump(a[0],'@0',a[1],a[2],a[3],a[4],a[5],a[6],a[7])
        json.dump(s.opt,open(D+'/parts.json','w')); subprocess.check_call(['node','assemble2.mjs',s.id,D,f'{OUT}/{s.id}.glb'])
def base(id,**k):
    s=Fix(id); s.snap(**k); return s
def generic(id): s=base(id); s.matte(); s.smooth_skin(); return s
if __name__=='__main__':
    sys.modules['fixup']=sys.modules['__main__']
    a=[x for x in sys.argv[1:] if x[0]!='-']
    from fixes import ALL; import natural
    for k in(FACE if a==['all'] else a): t=time.time(); (ALL.get(k) or generic)(*(() if k in ALL else (k,))).save(); print(k,round(time.time()-t,1),'s',flush=True)
