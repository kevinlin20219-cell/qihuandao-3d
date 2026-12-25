"""逐个修人物。python3 fixup.py <id...|all>。保留原造型：脸换成干净面片，头发 / 皮肤 / 衣服互相串的颜色按部位归位，材质改哑光，坏面拆掉，破口补上。"""
import sys, os, json, subprocess, time
import numpy as np, cv2
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from face import *; from kit import *; from bake import noise, part, build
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
        # 耳朵窝里的暗色块也是皮肤
        ey=c0=s.c['eL'][1]; w=np.abs(s.f.X[s.f.M]-s.x0); hw=np.percentile(w,99); s.ears=[]
        for sg in(-1,1):
            q=(L==SKN)&((s.cen[:,0]-s.x0)*sg>hw+.004)&(np.abs(s.cen[:,1]-ey+.008)<.045)
            if q.sum()<20: continue
            q&=np.abs(s.cen[:,2]-s.neck(ey)[1]+.01)<.045; e=np.average(s.cen[q],axis=0,weights=s.area[q]) if q.sum()>10 else np.array([9.,9,9]); s.ears.append(e); d3=np.linalg.norm((s.cen-e)*[1.,1,1],axis=1); z=np.nonzero((d3<.040)&(L!=SKN)&((s.cen[:,0]-s.x0)*sg>hw-.004))[0]; _,qq=T.query(s.cen[z],k=36); v=(np.sqrt(s.area[qq])*(L[qq]==SKN)).sum(1)/np.sqrt(s.area[qq]).sum(1); L[z[(v>.52)|((v>.34)&(d3[z]<.017))]]=SKN
        # 脖子一圈：朝外的是脖子，朝里的是帽兜内侧
        # 飘在脸前面的「肤色」其实是串了色的发丝
        u,v=s.f.px(s.cen[:,0],s.cen[:,1]); inb=(u>0)&(u<SZ)&(v>0)&(v<SZ); iu,iv=np.clip(u.astype(int),0,SZ-1),np.clip(v.astype(int),0,SZ-1); dz=s.cen[:,2]-s.f.Zs[iv,iu]; L[inb&(s.f.D[iv,iu]>0)&(L==SKN)&(dz>np.where(s.cen[:,1]>s.c['eL'][1]+.03,.0020,.0035))&(dz<.08)&(s.cen[:,1]>s.c['nos'][1]+.012)]=HAIR; s.stain=inb&(s.f.D[iv,iu]>.004)&(np.abs(dz)<.0022)
        z=(s.cen[:,1]<s.chin+.012)&(s.cen[:,1]>s.chin-.075)&(r<.095); L[z&(out<-.15)&(L==SKN)]=CLO; s.out,s.rr=out,r; return L
    def snap(s,mi=0,skin_h=.0045,hair=True,rough=None):
        "颜色按部位归位"
        o=s.o; ok,P,N,T=o.texel(mi); im=o.im[mi,'map'].reshape(-1,3); c=im[ok]; L=s.lab[T]; hd=P[:,1]>s.chin-.075
        sk=isskin(c); ha=ishair(c); new=c.copy()
        k=(L==SKN)&hd
        if k.any(): src=k&sk; a,_=vavg(P[src],c[src],np.ones(src.sum()),P[k],skin_h,1.2); dv=np.abs(c[k]-a).max(1); src2=np.nonzero(k)[0][(dv<.09)&sk[k]]; a,_=vavg(P[src2],c[src2],np.ones(len(src2)),P[k],skin_h,1.4); new[k]=a
        if hair:
            k=(L==HAIR)&hd; src=k&ha; a,_=vavg(P[src],c[src],np.ones(src.sum()),P[k],.008,1.3); bad=(~ha[k])|(luma(c[k])-luma(a)>.16); l=np.nonzero(k)[0][bad]; new[l]=a[bad]*(.90+.24*noise(P[l]*[1,.35,1],420))[:,None]
        k=(L==CLO)&(P[:,1]>s.chin-.12)&(P[:,1]<s.chin+.03)&(sk)&(s.rad(P)[0]<.13)
        src=(L==CLO)&(~sk)&(P[:,1]<s.chin+.06)&(P[:,1]>s.chin-.2)
        if k.any() and src.any(): a,_=vavg(P[src],c[src],np.ones(src.sum()),P[k],.008,1.5); new[k]=a
        im[ok]=new; s.pad(mi)
    def pad(s,mi):
        "边缘外扩，免得接缝漏色"
        o=s.o; ok=o.texel(mi)[0]; t=o.tex; im=o.im[mi,'map']; m=np.zeros(t*t,np.float32); m[ok]=1; m=m.reshape(t,t); b=cv2.GaussianBlur(im*m[...,None],(0,0),2.); w=cv2.GaussianBlur(m,(0,0),2.); u=(m<.5)&(w>.01); im[u]=(b/np.maximum(w,1e-4)[...,None])[u]
    def paint(s,fn,mi=0,rough=None,flat=False):
        "fn(P,N,c)→(蒙版, 新颜色)；按三维位置改颜色"
        o=s.o; ok,P,N,T=o.texel(mi); im=o.im[mi,'map'].reshape(-1,3); c=im[ok]; m,q=fn(P,N,c); m=np.asarray(m,float); im[ok]=c+(q-c)*m[:,None]
        if rough is not None: r=o.im[mi,'roughnessMap'].reshape(-1,3); r[ok,1]=r[ok,1]+(rough-r[ok,1])*m
        if flat: n=o.im[mi,'normalMap'].reshape(-1,3); n[ok]=n[ok]+(np.array([.5,.5,1])-n[ok])*m[:,None]
    def matte(s,mi=0,cloth=.84,skin=.62,hair=.58,metal=False):
        o=s.o; ok,P,N,T=o.texel(mi); r=o.im[mi,'roughnessMap'].reshape(-1,3); g=r[ok]; L=s.lab[T]; sk=isskin(o.im[mi,'map'].reshape(-1,3)[ok]); t=np.where(sk,skin,np.where(L==HAIR,hair,cloth)); g[:,1]=np.where(sk,skin,np.maximum(g[:,1]*.25+t*.75,t*.94)); g[:,2]=0 if not metal else g[:,2]*metal; r[ok]=g
        n=o.im[mi,'normalMap'].reshape(-1,3); q=n[ok]; k=sk&(P[:,1]>s.chin-.08); q[k]=q[k]*.15+np.array([.5,.5,1])*.85; n[ok]=q
    def smooth_skin(s,h=.014):
        "耳朵、脸侧、脖子的法线重算：去掉三角折面"
        o=s.o; vs=np.zeros(len(o.P),bool); vs[np.unique(o.F[(s.lab==SKN)&s.keep&(s.cen[:,1]>s.chin-.08)])]=1; i=np.nonzero(vs)[0]; fi=np.nonzero(vs[o.F].any(1)&s.keep&(s.lab==SKN))[0]; T=cKDTree(s.cen[fi]); N=np.zeros((len(i),3)); nb=T.query_ball_point(o.P[i],h)
        for a,q in enumerate(nb):
            q=fi[np.array(q,int)] if len(q) else fi[[T.query(o.P[i[a]])[1]]]; w=s.area[q]*np.maximum((s.fn[q]*o.N[i[a]]).sum(1),0)**1.5*np.exp(-(np.linalg.norm(s.cen[q]-o.P[i[a]],axis=1)/h*1.3)**2); N[a]=(s.fn[q]*w[:,None]).sum(0) if w.sum()>0 else o.N[i[a]]
        s.N[i]=unit(N)
    def join_face(s):
        "脸片边上的法线向原来的皮肤靠，看不出接缝"
        v,n,f,uv=s.f.mesh(); D=samp(s.f.D.astype(np.float32)[...,None],uv[:,0],uv[:,1])[:,0]; i=np.unique(s.o.F[(s.lab==SKN)&s.keep]); T=cKDTree(s.P[i]); d,q=T.query(v,k=4); w=1/(d+1e-4); m=unit((s.N[i][q]*w[...,None]).sum(1)); t=(ss(.012,.001,D)*(d[:,0]<.012))[:,None]; n=unit(n*(1-t)+m*t); 
        # 反过来：贴着脸片的旧皮肤顶点也向脸片靠
        Tv=cKDTree(v); d,q=Tv.query(s.P[i]); k=d<.008; s.N[i[k]]=unit(s.N[i[k]]*.5+n[q[k]]*.5); return v,n.astype(np.float32),f,uv
    def kill(s,m): s.keep&=~m
    def neckfix(s,yf,yb,hood,tee=None,ylow=.085,rn=.053,mi=0,src_lo=.16,txw=.046,rib=None):
        "脖子一圈重画：朝外、离轴近的是脖子（上）和内搭领口（下），朝里的一律是帽兜里子。yf/yb：内搭领口前、后高度；hood(c)：帽兜颜色判断"
        o=s.o; ok,P,N,T=o.texel(mi); im=o.im[mi,'map'].reshape(-1,3); c=im[ok]; r,d=s.rad(P); FN=s.fn[T]; out=(FN[:,[0,2]]*d).sum(1); z=(P[:,1]>s.chin-ylow)&(P[:,1]<s.chin+.016)&(r<.150); cs=d[:,1]; e=yf+(yb-yf)*(.5-.5*cs)**.8; nk=z&(out>-.12)&(r<rn); nh=s.lab[T]!=HAIR; und=nh&(FN[:,1]<-.28)&(P[:,1]>s.chin-.022)&(P[:,1]<s.chin+.03)&(r<.12)&(out>-.5)&(P[:,2]>s.neck(P[:,1])[1]-.02); und|=nh&(P[:,1]>s.chin-.012)&(P[:,1]<s.chin+.03)&(np.abs(P[:,0]-s.x0)<.055)&(P[:,2]>s.neck(P[:,1])[1]+.045); sk=(nk&(P[:,1]>=e))|und; fr_=z&(cs>.30)&(r<.10)&(P[:,1]<e)&(FN[:,2]>-.1)&~hood(c)&(luma(c)>.45)&(np.abs(P[:,0]-s.x0)<txw); te=((nk&(P[:,1]<e))|fr_)&~und; nk=nk|und|fr_; 
        hsrc=hood(c)&(P[:,1]>s.chin-src_lo)&(P[:,1]<s.chin+.03)&~nk; hd=z&~nk&((out<.05)|isskin(c)|ishair(c))&(P[:,1]<s.chin+.012)&~hood(c)&(s.lab[T]!=HAIR)&((r<.085)|(cs<.1)|isskin(c))
        if hd.any(): a,_=vavg(P[hsrc],c[hsrc],np.ones(hsrc.sum()),P[hd],.012,1.6); c[hd]=a*(.90+.06*noise(P[hd],300))[:,None]
        good=isskin(c)&(s.lab[T]==SKN)&(P[:,1]>s.chin-.02)&(P[:,1]<s.chin+.08); a,_=vavg(P[good],c[good],np.ones(good.sum()),P[sk],.014,2.); g=np.clip((P[sk,1]-e[sk])/.03,0,1)[:,None]; c[sk]=a*(.90+.10*g)*np.array([1,.985,.97]); s.lab[np.unique(T[sk])]=SKN
        if tee: w=(e[te]-P[te,1]); c[te]=hx(tee)*(1-.13*ss(.0015,.0,np.abs(w-.0095))-.10*ss(.0016,0,w))[:,None]
        if rib: i=np.nonzero(te)[0]; w=e[i]-P[i,1]; c[i]=mixc(c[i],hx(rib),ss(.0155,.0145,w))
        im[ok]=c; n=o.im[mi,'normalMap'].reshape(-1,3); q=np.nonzero(sk|te)[0]; n[ok[q]]=[.5,.5,1]; s.pad(mi)
    def nearW(s,sel=None):
        "跟着最近的旧表面走的权重"
        o=s.o; i=np.unique(o.F[s.keep if sel is None else s.keep&sel]); T=cKDTree(o.P[i]); mp=np.array([s.r.ix.get(n,0) for n in o.names])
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
        o=s.o; sg=1 if side=='F' else -1; x0,x1,y0,y1=min(x),max(x),min(y),max(y); K=s.keep if keep is None else s.keep&keep; P0=o.P; o.P=s.P if sg>0 else (s.P*[-1,1,-1]).astype(np.float32); C,Z,N,T=o.front(x0,x1,y0,y1,ppm,K); o.P=P0; ok=~np.isnan(Z); z=fill(np.nan_to_num(Z).astype(np.float32),ok,(6,20,60)); z=cv2.dilate(z,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(up*ppm)+1,)*2)) if up else z; zr=np.where(ok,np.nan_to_num(Z),-9); z=cv2.GaussianBlur(z,(0,0),ppm*(.0022+up*.6)); z=z+(max(0,min(.008,float(np.percentile((zr-z)[ok],99.95))))+.0003 if up else 0); gy,gx=np.gradient(z,1/ppm)
        def f(X,Y,h=0.):
            X,Y=np.asarray(X,float),np.asarray(Y,float); u,v=(X-x0)/(x1-x0),(y1-Y)/(y1-y0); g=lambda A:samp(A.astype(np.float32)[...,None],u,v)[:,0]; n=unit(np.c_[-g(gx),g(gy),np.ones(len(X))]); p=np.c_[X,Y,g(z)]+n*np.broadcast_to(h,X.shape)[:,None]; 
            return (p,n) if sg>0 else (p*[-1,1,-1],n*[-1,1,-1])
        return f
    def decal(s,draw,shape,cx,cy,size,side='F',lift=.0012,rim=.0002,rings=7,dens=1.6,rough=.85,keep=None):
        "补一枚清楚的图案：shape(角度)→半径比例；draw(画布) 以 [-1,1] 画"
        S_=512; sf,c=surf(S_,S_); c.scale(S_/2,-S_/2); c.translate(1,-1); draw(c); im=arr(sf); n=72; a=np.arange(n)/n*2*np.pi; r=np.linspace(0,1,rings+1)[1:]; R=shape(a); X=np.r_[0,(r[:,None]*R*np.cos(a)).ravel()]; Y=np.r_[0,(r[:,None]*R*np.sin(a)).ravel()]; m=size*1.3; f=s.topo((cx-m,cx+m),(cy-m,cy+m),side,1500,keep,up=.0045); h=np.r_[lift,np.repeat(np.where(np.arange(rings)==rings-1,rim,lift),n)]; p,nn=f(cx+X*size,cy+Y*size,h)
        F=[[0,1+(j+1)%n,1+j][::-1] for j in range(n)]; 
        for i in range(rings-1): q=1+i*n+np.arange(n); q2=1+i*n+(np.arange(n)+1)%n; F+=np.stack([q,q+n,q2+n],-1).tolist()+np.stack([q,q2+n,q2],-1).tolist()
        F=fixw(p.astype(np.float32),np.array(F,np.int32),nn); st=np.c_[X*.5+.5,.5-Y*.5]
        i,w=s.nearW(keep)(p[:1]); i2,w2=s.nearW(keep)(p); D=np.zeros((len(p),len(s.r.names))); [np.add.at(D,(np.arange(len(p)),i2[:,b]),w2[:,b]) for b in range(4)]; D=D.mean(0,keepdims=True); one=s.r.top(D); Wd=lambda P:(np.repeat(one[0],len(P),0),np.repeat(one[1],len(P),0))
        s.flatten(cx,cy,size*1.06,f,keep,side,one)
        s.add(part('decal',(p.astype(np.float32),nn.astype(np.float32),F,st),lambda q:(samp(im,q.st[:,0],q.st[:,1])[:,:3],rough),Wd,dens=dens,ao=.35,cast=False))
    def flatten(s,cx,cy,R,f,keep,side,one):
        "图案底下的旧表面压平，权重统一，动起来也不会顶穿"
        o=s.o; vs=np.unique(o.F[s.keep if keep is None else s.keep&keep]); P=s.P[vs]; d=np.hypot(P[:,0]-cx,P[:,1]-cy); k=d<R*1.35
        if side!='F': return
        vs,P,d=vs[k],P[k],d[k]; q,n=f(P[:,0],P[:,1]); t=ss(R*1.35,R,d); z=np.minimum(P[:,2],q[:,2]-.0012); s.P[vs,2]=P[:,2]*(1-t)+z*t; mp=[o.names.index(s.r.names[j]) for j in one[0][0]]; a=t>.5; s.JI[vs[a]]=mp; s.JW[vs[a]]=one[1][0]
    def ribbon(s,P,w,th,paintf,side='F',n=40,lift=.0006,dens=1.,keep=None,name='ribbon'):
        "贴着衣服走的一条带子（拉链、滚边）"
        P=cat(np.c_[np.asarray(P,float),np.zeros(len(P))],n)[:,:2]; f=s.topo((P[:,0].min()-.02,P[:,0].max()+.02),(P[:,1].min()-.02,P[:,1].max()+.02),side,1500,keep,up=.002); p,nn=f(P[:,0],P[:,1],lift); p=np.c_[[np.convolve(np.pad(p[:,i],2,'edge'),np.ones(5)/5,'valid') for i in range(3)]].T; s.add(part(name,sweep(p,np.array([[-1,-.6],[-1,.5],[-.6,1],[.6,1],[1,.5],[1,-.6]],float),w/2,th,nn),paintf,s.nearW(keep),dens=dens,ao=.5,cast=False))
    def refill(s,mask,src,mi=0,h=.008,flat=True,var=.06,extra=None):
        "mask 里的像素改成附近 src 像素的颜色（清掉旧图案、串色、污点）；mask/src: fn(P,N,c,L)→布尔"
        o=s.o; ok,P,N,T=o.texel(mi); im=o.im[mi,'map'].reshape(-1,3); c=im[ok]; L=s.lab[T]; m=np.asarray(mask(P,N,c,L),bool); q=np.asarray(src(P,N,c,L),bool)&~m
        if not m.any() or not q.any(): print('  refill 空',s.id,m.sum(),q.sum()); return
        a,_=vavg(P[q],c[q],np.ones(q.sum()),P[m],h,1.6); c[m]=a*(1+var*(noise(P[m],300)-.5))[:,None]; im[ok]=c
        if flat: n=o.im[mi,'normalMap'].reshape(-1,3); x=n[ok]; x[m]=x[m]*.12+np.array([.5,.5,1])*.88; n[ok]=x
        s.pad(mi)
    def regroup(s,pal,reg,mi=0,h=.0022,det=.8,tau=.10,flatten=0.):
        "把区域里的颜色归到几种布料色，边界重新切干净。pal=[(r,g,b)|hex...]"
        o=s.o; ok,P,N,T=o.texel(mi); im=o.im[mi,'map'].reshape(-1,3); c=im[ok]; m=np.nonzero(np.asarray(reg(P,N,c,s.lab[T]),bool))[0]; p,x=P[m],c[m]; M=np.array([hx(q) if isinstance(q,str) else q for q in pal],float); 
        for _ in range(4): d=np.stack([np.linalg.norm((x-q)*[1,1,1],axis=1) for q in M],1); k=d.argmin(1); M=np.array([np.median(x[k==i],0)*.6+M[i]*.4 if (k==i).sum()>200 else M[i] for i in range(len(M))])
        d=np.stack([np.linalg.norm(x-q,axis=1) for q in M],1); w=np.exp(-(d-d.min(1,keepdims=True))/tau); w/=w.sum(1,keepdims=True); K=len(M); pr=np.zeros((len(p),K))
        for i in range(0,K,3): t=np.zeros((len(p),3)); t[:,:min(3,K-i)]=w[:,i:i+3]; a,_=vavg(p,t,np.ones(len(p)),p,h,1.1); pr[:,i:i+3]=a[:,:min(3,K-i)]
        k2=pr.argmax(1); y=x.copy()
        for i in range(K):
            q=k2==i; good=q&(k==i)&(d[:,i]<.22)
            if good.sum()<50 or not q.any(): continue
            a,_=vavg(p[good],x[good],np.ones(good.sum()),p[q],.007,1.6); dt=(x[q]-a)*(k[q]==i)[:,None]; dt=dt*np.minimum(1,.10/np.maximum(np.abs(dt).max(1),1e-6))[:,None]; y[q]=(a*(1-flatten)+M[i]*flatten)+dt*det
        c[m]=y; im[ok]=c; s.pad(mi); return M
    def eyekill(s,k=1.6,dz=.02):
        "眼睛周围残留的旧睫毛碎片"
        P,c=s.cen,s.col; e=np.minimum(s.f.ell(s.c['eL'],k),s.f.ell(s.c['eR'],k)); u,v=s.f.px(P[:,0],P[:,1]); iu,iv=np.clip(u.astype(int),0,SZ-1),np.clip(v.astype(int),0,SZ-1); s.kill((u>0)&(u<SZ)&(v>0)&(v<SZ)&(e[iv,iu]<1)&(np.abs(P[:,2]-s.f.Zs[iv,iu])<dz)&~isskin(c)&((s.f.D[iv,iu]>.0005)|(e[iv,iu]*k<1.30)))
    def stains(s): s.kill(s.stain&(s.lab!=SKN))
    def cheeks(s,top=None):
        "脸片下半部分外面贴着的杂片（男孩脸上没有垂下来的头发）"
        P,c=s.cen,s.col; u,v=s.f.px(P[:,0],P[:,1]); iu,iv=np.clip(u.astype(int),0,SZ-1),np.clip(v.astype(int),0,SZ-1); inb=(u>0)&(u<SZ)&(v>0)&(v<SZ); s.kill(inb&(s.f.D[iv,iu]>.0005)&(P[:,1]<(top or s.c['eL'][1]-.018))&(np.abs(P[:,2]-s.f.Zs[iv,iu])<.02)&(s.lab!=SKN))
    def add(s,*p): s.extra+=p
    def save(s,tex_extra=1024,rays=32):
        s.stains()
        D=f'{BK}/{s.id}'; os.makedirs(D,exist_ok=True); [os.remove(f'{D}/{f}') for f in os.listdir(D) if not os.path.isdir(f'{D}/{f}')]; o=s.o; w=lambda n,a,t:np.ascontiguousarray(np.asarray(a,t)).tofile(f'{D}/{n}.bin'); v,n,f,uv=s.join_face()
        w('P',s.P,np.float32); w('N',s.N,np.float32); w('JW',s.JW,np.float32); w('JI',s.JI,np.uint16); w('keep',s.keep,np.uint8)
        for (mi,k),im in o.im.items(): cv2.imwrite(f"{D}/tex_{mi}_{dict(map='color',normalMap='normal',roughnessMap='orm')[k]}.png",(np.clip(im if k=='map' else cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA),0,1)[...,::-1]*255+.5).astype(np.uint8))
        F_=s.f; cv2.imwrite(f'{D}/face_color.png',(F_.img[...,::-1]*255+.5).astype(np.uint8)); q=np.stack([np.zeros((SZ,SZ)),F_.rough,np.ones((SZ,SZ))],-1); cv2.imwrite(f'{D}/face_orm.png',(cv2.resize(q,(512,512),interpolation=cv2.INTER_AREA)*255).astype(np.uint8))
        def dump(name,mat,v,n,f,uv,names,ji,jw,m0=None):
            for k,a,t in(('pos',v,np.float32),('nor',n,np.float32),('uv',uv,np.float32),('ji',ji,np.uint16),('jw',jw,np.float32),('idx',f,np.uint32)): w(f'{name}_{k}',a,t)
            if m0 is not None: w(f'{name}_m0',m0,np.float32)
            s.opt['parts'].append(dict(name=name,mat=mat,names=names,morph=m0 is not None))
        one=lambda v:(np.tile([0,0,0,0],(len(v),1)),np.tile([1.,0,0,0],(len(v),1))); dump('face','face',v,n,f,uv,['Head'],*one(v)); L=s.f.lids(); dump('lids','face',L[0],L[1],L[2],L[3],['Head'],*one(L[0]),m0=L[4]-L[0])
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
    from fixes import ALL
    for k in(FACE if a==['all'] else a): t=time.time(); (ALL.get(k) or generic)(*(() if k in ALL else (k,))).save(); print(k,round(time.time()-t,1),'s',flush=True)
