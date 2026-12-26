"""修脸：从正面把原来的脸「拓」下来，做成一片干净的脸面片（形状照旧、去掉坑洼），贴图单独一张 1024，重画眼睛、眉毛、嘴；眼皮单独一片，带眨眼形态。"""
import os
import numpy as np, cv2, cairocffi as ca, fast_simplification as fs
from old import *; from kit import cat, unit, ss, normals, fixw
from head import hx, mixc, arr, surf, samp
PPM=4000; SZ=1024; WM=SZ/PPM
# 单位：x 厘米、y 米。eye=(中心x, 中心y, 半宽cm, 上高mm, 下高mm)，iris=(中心x, y, 半径cm)；左右眼分开写
FACE=dict(
 tangtuan=dict(y0=1.146,ylo=-.0035,eL=(5.15,1.2825,2.50,20.,18.5),eR=(-5.25,1.2825,2.55,20.,18.5),iL=(4.55,1.2800,1.78),iR=(-4.55,1.2800,1.78),own=True,nos=(1.2,1.2400),mouth='smile',m=[(-5.0,1.2265),(-2.6,1.2165),(0,1.2140),(2.6,1.2160),(4.9,1.2260)],lash=0,iris='6a3d1e'),
 hanhan=dict(up=.845,y0=1.120,eL=(5.8,1.2450,2.80,25.,23.5),eR=(-5.4,1.2450,2.80,25.,23.5),iL=(5.25,1.2430,1.98),iR=(-4.85,1.2430,1.98),bL=[(3.1,1.2890),(5.6,1.2985),(9.1,1.2840)],bR=[(-2.9,1.2890),(-5.4,1.2985),(-8.9,1.2840)],bw=5.0,bc='44281a',nos=(.9,1.2020),mouth='smile',m=[(-3.6,1.1870),(-1.9,1.1812),(.1,1.1795),(2.1,1.1812),(3.9,1.1870)],lash=3,iris='6b3b1c'),
 jiaxun=dict(y0=1.018,eL=(5.9,1.1260,2.75,20.5,20.),eR=(-6.0,1.1260,2.80,20.5,20.),iL=(5.15,1.1235,1.88),iR=(-5.25,1.1235,1.88),nos=(.9,1.0850),mouth='open',shut=[(-3.3,1.0645),(-1.8,1.0555),(0,1.0528),(1.85,1.0557),(3.4,1.0655)],mx=(-3.7,3.75),my=(1.0705,1.0648,1.0405),lash=1,iris='5c3018',bang=1.182),
 paipai=dict(up=.845,y0=.950,eL=(6.0,1.0820,2.90,24.5,24.),eR=(-6.0,1.0820,2.90,24.5,24.),iL=(5.3,1.0795,2.12),iR=(-5.35,1.0795,2.12),bL=[(2.7,1.1405),(5.4,1.1475),(8.7,1.1340)],bR=[(-2.7,1.1405),(-5.4,1.1475),(-8.7,1.1340)],bw=4.8,bc='53301f',nos=(.85,1.0430),mouth='smile',m=[(-3.6,1.0245),(-1.9,1.0205),(0,1.0192),(1.9,1.0205),(3.6,1.0250)],lash=3,iris='70431f'),
 beibei=dict(up=.845,y0=.920,eL=(5.95,1.0275,2.72,23.,22.),eR=(-5.8,1.0275,2.78,23.,22.),iL=(5.35,1.0260,1.92),iR=(-5.15,1.0260,1.92),nos=(.7,.9925),mouth='smile',m=[(-2.7,.9745),(-1.3,.9705),(.2,.9692),(1.7,.9705),(3.1,.9750)],lash=3,iris='4f2d1c',bang=1.062),
 youyou=dict(up=.845,y0=.868,eL=(5.65,.9825,2.62,24.,23.),eR=(-5.35,.9825,2.65,24.,23.),iL=(5.05,.9795,1.98),iR=(-4.80,.9795,1.98),bL=[(3.3,1.0330),(5.4,1.0415),(8.6,1.0265)],bR=[(-3.1,1.0330),(-5.2,1.0415),(-8.3,1.0265)],bw=4.8,bc='4a2c1c',nos=(.85,.9480),mouth='open',shut=[(-3.05,.9245),(-1.65,.9155),(.05,.9126),(1.75,.9156),(3.15,.9250)],mx=(-3.75,3.85),my=(.9310,.9255,.8995),lash=3,iris='6a3a1a'),
 oudi=dict(up=.845,y0=.868,eL=(5.15,.9815,2.52,22.5,21.5),eR=(-5.15,.9815,2.62,22.5,21.5),iL=(4.50,.9790,1.80),iR=(-4.65,.9790,1.80),bL=[(2.2,1.0265),(5.2,1.0345),(8.2,1.0195)],bR=[(-2.2,1.0265),(-5.2,1.0345),(-8.2,1.0195)],bw=5.8,bc='43291b',nos=(.9,.9435),mouth='open',mx=(-3.75,3.75),my=(.9290,.9240,.9010),lash=1,iris='6b3c1c'),
 jiashuo=dict(up=.845,y0=.698,eL=(5.45,.8255,2.88,25.5,25.),eR=(-5.90,.8255,2.75,25.5,25.),iL=(4.85,.8225,2.08),iR=(-5.45,.8225,2.08),bL=[(3.0,.8880),(5.3,.8905),(8.9,.8650)],bR=[(-3.6,.8880),(-6.0,.8905),(-9.5,.8650)],bw=4.4,bc='4a2f20',nos=(.95,.7925),mouth='open',mx=(-4.15,3.85),my=(.7680,.7625,.7385),lash=1,iris='6a3a1b'))
def luma(c): return c@np.array([.3,.59,.11])
def isskin(c): return (c[...,0]>.58)&(c[...,0]-c[...,2]>.13)&(c[...,0]-c[...,2]<.64)&(c[...,0]-c[...,1]>.05)&(c[...,1]>.36)&(c[...,1]-c[...,2]>-.012)&(c[...,1]-c[...,2]<.30)
def GB(v,s):
    "大半径模糊先缩小再做"
    v=v.astype(np.float32); k=min(32,int(s//5)); 
    if k<2: return cv2.GaussianBlur(v,(0,0),s)
    h,w=v.shape[:2]; q=cv2.resize(v,(max(8,w//k),max(8,h//k)),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q,(0,0),s/k),(w,h),interpolation=cv2.INTER_CUBIC if v.ndim==9 else cv2.INTER_LINEAR)
def mblur(v,m,s):
    "只算有效像素的高斯模糊"
    m=m.astype(np.float32); w=GB(m,s); a=GB(v*(m if v.ndim==2 else m[...,None]),s); return (a/np.maximum(w,1e-6)[...,None] if v.ndim==3 else a/np.maximum(w,1e-6)),w
def fill(v,m,ss_=(16,40,100,260)):
    out=np.where(m if v.ndim==2 else m[...,None],v,0).astype(np.float32); done=m.copy()
    for s in ss_:
        b,w=mblur(v,m,s); u=(~done)&(w>1e-3); out[u]=b[u]; done|=u
    return out
for _k in FACE: 'shut' in FACE[_k] and _k not in (os.environ.get('SHUT') or '').split(',') and FACE[_k].pop('shut') # shut：闭嘴微笑版的嘴线。用户 12-26 11:36 定用张嘴版，要闭嘴就 SHUT=youyou,jiaxun
class Face:
    def __init__(s,o):
        s.o=o; s.c=c=FACE[o.id]; s.cx=float(np.median(o.P[:,0][(o.P[:,1]>c['y0'])&(o.P[:,1]<c['y0']+.1)]))*0+.003; s.x0=s.cx-WM/2; s.y1=c['y0']+WM-.012; s.y0=s.y1-WM
        s.X,s.Y=np.meshgrid((np.arange(SZ)+.5)/PPM+s.x0,s.y1-(np.arange(SZ)+.5)/PPM); s.surface(); s.color()
    def px(s,x,y): return (np.asarray(x)-s.x0)*PPM,(s.y1-np.asarray(y))*PPM
    def ell(s,e,k=1.,add=0.):
        "眼睛开口的隐式值，<1 在里面"
        q=(tuple(e),k,add); s._e=getattr(s,'_e',{}); 
        if q not in s._e: s._e[q]=s._ell(e,k,add)
        return s._e[q]
    def _ell(s,e,k,add):
        x=(s.X-e[0]*.01)/(e[2]*.01*k+add); y=s.Y-e[1]; y=np.where(y>0,y/(e[3]*.001*s.c.get('up',.90)*k+add),-y/(e[4]*.001*k+add)); return np.sqrt(np.abs(x)**2.15+np.abs(y)**2.15)
    def surface(s):
        o,c=s.o,s.c; f=o.fcol(); lum=luma(f); cen=o.P[o.F].mean(1); ex,ey=cen[:,0],cen[:,1]; nz=np.cross(o.P[o.F[:,1]]-o.P[o.F[:,0]],o.P[o.F[:,2]]-o.P[o.F[:,0]])[:,2]
        def near(e,k): return ((ex-e[0]*.01)/(e[2]*.01*k))**2+((ey-e[1])/(np.maximum(e[3],e[4])*.001*k))**2<1
        ineye=near(c['eL'],1.28)|near(c['eR'],1.28); mb=c.get('mx') or (c['m'][0][0],c['m'][-1][0]); myc=c['my'][1] if 'my' in c else c['m'][2][1]; inm=(ex>mb[0]*.01-.006)&(ex<mb[1]*.01+.006)&(np.abs(ey-myc+.006)<.024)
        s.hair=(~isskin(f))&~ineye&~inm; reg=(ey>s.y0)&(ey<s.y1)&(cen[:,2]>o.P[:,2][(o.P[:,1]>c['y0'])].mean()-.02)
        keep=reg&~s.hair&(nz>0); C,Z,N,T=o.front(s.x0,s.x0+WM,s.y0,s.y1,PPM,keep); s.C,s.T=C,T; ok=~np.isnan(Z); Z0=np.nan_to_num(Z)
        # 多项式曲面稳健拟合，剔掉飘在前面的头发
        xn,yn=(s.X-s.cx)/.11,(s.Y-(s.y0+.12))/.11; B=np.stack([xn**i*yn**j for i in range(7) for j in range(7-i)],-1); m=ok&(isskin(C))&(N[...,2]>.35); q=m.copy(); sub=np.zeros_like(m); sub[::6,::6]=1
        for it in range(8): u=q&sub; w,*_=np.linalg.lstsq(np.vstack([B[u],np.eye(B.shape[-1])*.35]),np.r_[Z0[u],np.zeros(B.shape[-1])],rcond=None); r=Z0-B@w; q=m&(r<max(.0035,.012-.002*it))&(r>-.010)
        poly=B@w; nose=(np.abs(s.X-s.cx)<.024)&(np.abs(s.Y-c['nos'][1]-.006)<.026); eye=(s.ell(c['eL'],1.12)<1)|(s.ell(c['eR'],1.12)<1); good=ok&((np.abs(r)<.0055)|((nose|eye)&(np.abs(r)<.026))); mo=s.mouthmask(.014 if 'shut' in c else .004); mbt=c['my'][2] if 'my' in c else c['m'][2][1]; good|=ok&isskin(C)&(s.Y<mbt-.004)&(np.abs(r)<.06)&(N[...,2]>.05); good&=~mo; en=np.minimum(s.ell(c['eL'],1.),s.ell(c['eR'],1.)); good&=~((en>.98)&(en<1.50)&(s.Y>min(c['eL'][1],c['eR'][1])-.012))
        R=fill(r.astype(np.float32),good,(8,20,60)); R1=cv2.GaussianBlur(R,(0,0),5.); R2=GB(R,17.); nw=GB(nose,9.); R=R1*nw+R2*(1-nw); e=np.clip(1.25-np.minimum(s.ell(c['eL'],1.),s.ell(c['eR'],1.)),0,.5)*2; e=cv2.GaussianBlur(e.astype(np.float32),(0,0),6); R=R*(1-e)+R2*e; mm=GB(mo,14); R=R*(1-mm)+GB(R,20)*mm
        by=max([q[1] for k in('bL','bR') if k in c for q in c[k]]+[c['eL'][1]+c['eL'][3]*.001+.010]); fw=ss(by-.004,by+.010,s.Y).astype(np.float32); R3=GB(fill(r.astype(np.float32),good&(np.abs(r)<.0045),(30,60,140)),34.); R=R*(1-fw)+R3*fw; mb_=(c['my'][2] if 'my' in c else c['m'][2][1])-(.018 if 'shut' in c else .005); lw=ss(mb_+.002,mb_-.006,s.Y).astype(np.float32); okc=ok&isskin(C)&(N[...,2]>.05); R4=cv2.GaussianBlur(fill(r.astype(np.float32),okc,(8,20,60)),(0,0),6.); lw*=cv2.GaussianBlur(cv2.dilate(okc.astype(np.uint8),np.ones((9,9))).astype(np.float32),(0,0),6.); R=R*(1-lw)+R4*lw; s.Zpoly=poly; s.Zs=(poly+R).astype(np.float32); s.ok=ok
        if c['mouth'] in('open','grin') and 'shut' not in c: d=cv2.GaussianBlur(s.mouthmask(-.0008).astype(np.float32),(0,0),4.5); s.Zs-=d*(.0045 if c['mouth']=='open' else .0022)
        # 面片范围
        g=isskin(C)&ok&(N[...,2]>np.where(s.Y<(c['my'][2] if 'my' in c else c['m'][2][1]),.10,.26))&((np.abs(r)<.011)|(s.Y<(c['my'][2] if 'my' in c else c['m'][2][1])-.001)); g|=(s.ell(c['eL'],1.46)<1)|(s.ell(c['eR'],1.46)<1)|mo|nose|(s.mouthmask(.009)); g=g.astype(np.uint8); K=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)); g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,K(61)); g=cv2.morphologyEx(g,cv2.MORPH_OPEN,K(41)); n_,lab=cv2.connectedComponents(g); g=(lab==lab[int(s.px(0,c['nos'][1])[1]),SZ//2]); inv=(~g).astype(np.uint8); n_,lab=cv2.connectedComponents(inv); g|=(lab!=lab[0,0])&(lab!=lab[0,-1])&(lab!=lab[-1,0])&(lab!=lab[-1,SZ//2])&(inv>0); g=cv2.morphologyEx(g.astype(np.uint8),cv2.MORPH_CLOSE,K(91))>0; g&=~(s.Y>c.get('bang',9)-.004)
        near_=cv2.dilate((ok&((np.abs(r)<.014)|((s.Y<mbt-.004)&okc))).astype(np.uint8),K(15))>0; g&=near_|(s.Y>c['nos'][1]-.004)|(s.ell(c['eL'],1.32)<1)|(s.ell(c['eR'],1.32)<1)|mo|nose
        if c.get('bang'): # 刘海底下补一段额头
            w_=np.where(g[int(s.px(0,c['bang']-.012)[1])])[0]; up=(s.Y>c['bang']-.013)&(s.Y<c['bang']+.016)&(s.X>s.x0+(w_.min()+16)/PPM)&(s.X<s.x0+(w_.max()-16)/PPM); g|=up; g=cv2.morphologyEx(g.astype(np.uint8),cv2.MORPH_CLOSE,K(41))>0
        nn=np.gradient(cv2.GaussianBlur(s.Zs,(0,0),6),1/PPM); slope=np.hypot(*nn); g&=(slope<2.2)|nose|((s.ell(c['eL'],1.42)<1)|(s.ell(c['eR'],1.42)<1))|((slope<4.5)&(s.Y<(c['my'][2] if 'my' in c else c['m'][2][1]))); g&=s.Y>c['y0']+c.get('ylo',-.003); g=cv2.GaussianBlur(g.astype(np.float32),(0,0),9)>.5; n_,lab=cv2.connectedComponents(g.astype(np.uint8)); s.M=lab==lab[int(s.px(0,c['nos'][1])[1]),SZ//2]; s.D=cv2.distanceTransform(s.M.astype(np.uint8),cv2.DIST_L2,5)/PPM
        # 边缘往里沉一点，藏到原来的皮肤下面
        s.Zp=s.Zs+.0004-.0016*ss(.0035,.0,s.D)
    def mpoly(s,grow=0.):
        c=s.c
        if c['mouth']=='smile': return None
        (a,b),(yc,yt,yb)=c['mx'],c['my']; a,b=a*.01-grow,b*.01+grow; m,h=(a+b)/2,(b-a)/2; t=np.linspace(-1,1,33); top=np.c_[m+h*t,yt+(yc-yt)*np.abs(t)**2.0+grow]; bt=np.c_[m+h*t[::-1],yc-(yc-yb)*np.sqrt(np.clip(1-np.abs(t[::-1])**(2.1 if c['mouth']=='open' else 2.6),0,1))**(.95)-grow]; return np.vstack([top,bt[1:-1]])
    def mouthmask(s,g):
        c=s.c; im=np.zeros((SZ,SZ),np.uint8)
        if c['mouth']=='smile': P=np.array(c['m'])*[.01,1]; q=cat(np.c_[P,P[:,:1]*0],40)[:,:2]; x,y=s.px(q[:,0],q[:,1]); cv2.polylines(im,[np.c_[x,y].round().astype(np.int32)],False,1,max(1,int((g+.0015)*2*PPM))); return im>0
        q=s.mpoly(g); x,y=s.px(q[:,0],q[:,1]); cv2.fillPoly(im,[np.c_[x,y].round().astype(np.int32)],1); return im>0
    def color(s):
        o,c=s.o,s.c; C=s.C; feat=(s.ell(c['eL'],1.,.0065)<1)|(s.ell(c['eR'],1.,.0065)<1)|s.mouthmask(.011 if 'shut' in c else .0045)|(np.hypot((np.abs(s.X-s.cx)-c['nos'][0]*.01)/.0045,(s.Y-c['nos'][1])/.0035)<1)
        for b in('bL','bR'):
            if b in c: im=np.zeros((SZ,SZ),np.uint8); P=np.array(c[b])*[.01,1]; q=cat(np.c_[P,P[:,:1]*0],24)[:,:2]; x,y=s.px(q[:,0],q[:,1]); cv2.polylines(im,[np.c_[x,y].round().astype(np.int32)],False,1,int(c['bw']*.001*2.9*PPM)); feat|=im>0
        good=isskin(C)&s.ok&~feat; b0,w=mblur(C,good,30.); base=fill(C,good,(40,90,200,400)); dv=np.abs(C-base).max(-1); good&=dv<.075; good=cv2.erode(good.astype(np.uint8),np.ones((5,5)))>0
        sk=fill(C,good,(22,60,140,400)); sk=np.where(good[...,None],mblur(C,good,16.)[0],sk).astype(np.float32); sk=cv2.GaussianBlur(sk,(0,0),6); s.skin=sk.copy(); s.skinm=np.median(C[good],0)
        # 边缘 4 毫米和原来的颜色接上（原来脏的地方不接）
        ed=ss(.005,.001,s.D)*(np.abs(C-sk).max(-1)<.07)*s.ok; ed=cv2.GaussianBlur(ed.astype(np.float32),(0,0),2)[...,None]; im=sk.copy(); rough=np.full((SZ,SZ),.60,np.float32)
        # 额头上缘一点头发的影子
        x,y=s.px(s.cx,c['nos'][1]); g=np.clip(im,0,1)
        K=4 if False else 1; sf,cx=surf(SZ,SZ); cx.scale(PPM,-PPM); cx.translate(-s.x0,-s.y1); s.draw(cx); a=arr(sf); im=g*(1-a[...,3:])+a[...,:3]*a[...,3:]; s.img=np.clip(im,0,1); s.plain=1-cv2.dilate((a[...,3]>.02).astype(np.uint8),np.ones((9,9)))
        for e in('eL','eR'): v=s.ell(c[e],1.); rough=np.where(v<.99,.55,rough)
        if c['mouth']!='smile' and 'shut' not in c: rough=np.where(s.mouthmask(-.0005),.66,rough)
        s.rough=cv2.GaussianBlur(rough,(0,0),1.5)
        # 眼皮用的颜色条：放在贴图左下、右下角的空地
        for k,x0 in((0,8),(1,SZ-72)):
            e=c['eR' if k==0 else 'eL']; px,py=(int(v) for v in s.px(e[0]*.01,e[1]+e[3]*.001*s.c.get('up',.90)+.005)); v_=s.ell(e,1.); rg=(v_>1.30)&(v_<1.62)&(s.plain>0)&(s.Y>e[1]-.004)&(s.D>.002); col=(np.median(s.img[rg],0) if rg.sum()>200 else sk[np.clip(py,0,SZ-1),px])*[1.,.985,.985]; t=np.linspace(0,1,120)[:,None,None]; st=np.tile(col[None,None],(120,64,1))*(1-.10*t); st=np.where(t>.93,np.array([.20,.11,.09]),st); st=np.where((t>.905)&(t<=.93),st*.75,st); s.img[SZ-128:SZ-8,x0:x0+64]=st; s.rough[SZ-128:SZ-8,x0:x0+64]=.6
    # ---------- 画 ----------
    def draw(s,c):
        F=s.c; c.set_line_cap(ca.LINE_CAP_ROUND); c.set_line_join(ca.LINE_JOIN_ROUND)
        for sd,e,i,b in((1,F['eL'],F['iL'],F.get('bL')),(-1,F['eR'],F['iR'],F.get('bR'))): (s.eye_own(c,sd,e) if F.get('own') else s.eye(c,sd,e,i)); b and s.brow(c,sd,b)
        for sg in(-1,1):
            x,y=s.cx+sg*F['nos'][0]*.01,F['nos'][1]; c.save(); c.translate(x,y); c.rotate(sg*.35); c.scale(.0032,.0020); g=ca.RadialGradient(0,0,0,0,0,1); g.add_color_stop_rgba(0,.55,.22,.18,.80); g.add_color_stop_rgba(.55,.62,.28,.22,.55); g.add_color_stop_rgba(1,.7,.35,.3,0); c.set_source(g); c.arc(0,0,1,0,7); c.fill(); c.restore()
        s.smile(c) if F['mouth']=='smile' or 'shut' in F else s.openm(c)
    @staticmethod
    def poly(c,P): c.new_path(); c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.close_path()
    def outline(s,e,sd,k=1.,n=72):
        t=np.linspace(0,2*np.pi,n,endpoint=False); p=2/2.15; x=np.sign(np.cos(t))*np.abs(np.cos(t))**p*e[2]*.01; y=np.sign(np.sin(t))*np.abs(np.sin(t))**p; y=np.where(y>0,y*e[3]*s.c.get('up',.90),y*e[4])*.001; return np.c_[sd*x*k+e[0]*.01,y*k+e[1]]
    def eye(s,c,sd,e,i):
        F=s.c; O=s.outline(e,sd); n=len(O); ex,ey=e[0]*.01,e[1]; hx_=e[2]*.01; ht=e[3]*.001*s.c.get('up',.90)
        # 眼窝淡影
        c.save(); c.translate(ex,ey+ht*.35); c.scale(hx_*1.30,ht*1.42); g=ca.RadialGradient(0,0,.55,0,0,1); g.add_color_stop_rgba(0,.70,.34,.26,.42); g.add_color_stop_rgba(1,.80,.45,.36,0); c.set_source(g); c.arc(0,0,1,0,7); c.fill(); c.restore()
        # 眼白
        c.save(); s.poly(c,O); c.clip(); c.set_source_rgb(.975,.968,.962); c.paint(); g=ca.LinearGradient(ex-sd*hx_,0,ex+sd*hx_,0); g.add_color_stop_rgba(0,.86,.62,.58,.30); g.add_color_stop_rgba(.16,.9,.8,.78,.0); g.add_color_stop_rgba(.80,.8,.8,.84,.0); g.add_color_stop_rgba(1,.62,.58,.66,.42); c.set_source(g); c.paint()
        # 虹膜：内外眼白 1:1.5，不再往鼻子挤
        r=i[2]*.01*F.get('ir',1.)*(1. if F.get('up',.9)>=.89 else 1.08); x,y=ex-sd*.2*max(hx_-r,0),min(i[1]+.0012,ey+ht*.86-r*.80) if F.get('up',.9)>=.89 else ey+ht+.0020-r; B=hx(F['iris'])*.76; c.save(); c.translate(x,y); c.scale(r,r); g=ca.RadialGradient(0,0,0,0,0,1.035); 
        for t,k,a in((0,.40,1),(.5,.60,1),(.82,.78,1),(.93,.34,1),(.985,.26,1),(1,.26,0)): g.add_color_stop_rgba(t,*(B*k),a)
        c.set_source(g); c.arc(0,0,1.035,0,7); c.fill(); c.arc(0,0,.90,0,7); c.clip(); g=ca.RadialGradient(0,-.95,0,0,-.80,1.05); g.add_color_stop_rgba(0,*np.clip(B*2.05+[.10,.05,.0],0,1),.95); g.add_color_stop_rgba(.55,*np.clip(B*1.35,0,1),.55); g.add_color_stop_rgba(1,*B,0); c.set_source(g); c.paint()
        rg=np.random.default_rng(3)
        for _ in range(44): a=rg.uniform(0,6.28); c.move_to(np.cos(a)*.50,np.sin(a)*.50); c.line_to(np.cos(a)*.86,np.sin(a)*.86); c.set_line_width(.018); c.set_source_rgba(*np.clip(B*2,0,1),.15); c.stroke()
        c.arc(0,0,.56,0,7); c.set_source_rgb(.050,.032,.032); c.fill(); c.restore()
        # 上眼皮投影
        g=ca.LinearGradient(0,ey+ht,0,ey+ht*.10); g.add_color_stop_rgba(0,.14,.08,.12,.72); g.add_color_stop_rgba(.45,.24,.15,.20,.26); g.add_color_stop_rgba(1,.3,.2,.25,0); c.set_source(g); c.paint()
        for dx,dy,q,a in((-.30,.36,.20,.97),(.30,-.42,.10,.62),(.36,.30,.075,.70)): c.save(); c.translate(x+dx*r,y+dy*r); c.scale(q*r,q*r*1.08); c.arc(0,0,1,0,7); c.restore(); c.set_source_rgba(1,1,1,a); c.fill()
        c.restore()
        # 下眼线
        lo=O[n//2+3:n-3]; c.new_path(); c.move_to(*lo[0]); [c.line_to(*p) for p in lo[1:]]; c.set_line_width(.0008); c.set_source_rgba(.42,.20,.15,.55); c.stroke()
        # 上睫毛：外粗内细（O[0] 在外眼角）
        k=int(n*.5)+1; up=np.vstack([O[-3:],O[:k]]); t=np.linspace(0,1,len(up)); nr=unit(np.c_[up-[ex,ey]])[:,:2]; th=(.0008+(.0030 if F['lash']>1 else .0025)*ss(0,.10,t)*(1-.62*t))*(1-ss(.93,1,t)*.7); s.poly(c,np.vstack([up-nr*.0006,(up+nr*th[:,None])[::-1]])); c.set_source_rgb(.115,.062,.050); c.fill()
        L_={0:(),1:((.02,.0036,.2),),3:((.015,.0068,.10),(.085,.0066,.45),(.165,.0056,.75))}[F['lash']]
        for t0,ln,upk in L_:
            j=min(int(t0*(len(up)-1)),len(up)-2); p0=up[j]+nr[j]*th[j]*.5; d=unit(np.r_[nr[j]+[sd*.75,.18+upk*.35]]); tn=np.array([-d[1],d[0]]); q=np.linspace(0,1,9)[:,None]; mid=p0+d*ln*q+np.array([0,1.])*ln*.30*q**2; w=.00125*(1-q)**.8; s.poly(c,np.vstack([mid-tn*w,(mid+tn*w)[::-1]])); c.fill()
        if F['lash']==3: # 双眼皮
            cr=up[6:-7]+nr[6:-7]*(th[6:-7,None]+.0026); c.new_path(); c.move_to(*cr[0]); [c.line_to(*p) for p in cr[1:]]; c.set_line_width(.0008); c.set_source_rgba(.60,.28,.21,.50); c.stroke()
    def eye_own(s,c,sd,e):
        "汤团：照原来的眼形描清楚（上眼皮浓、外眼角上挑、下面没有黑框），虹膜往外挪一点，不斗鸡"
        k=.256e-3; Q=lambda a:np.c_[e[0]*.01+sd*(np.asarray(a,float)[:,0]-689)*k,e[1]-(np.asarray(a,float)[:,1]-420)*k]
        P=[(593,430),(599,396),(620,365),(655,346),(700,339),(745,352),(775,384),(787,424),(773,455),(746,475),(716,488),(688,495),(655,496),(624,485),(602,461)]; O=Q(cat(np.array([(*p,0) for p in P[-2:]+P+P[:3]],float),190)[:,:2]); O=O[20:171]
        cx_,cy_=e[0]*.01,e[1]; c.save(); c.translate(cx_,cy_+.004); c.scale(.034,.028); g=ca.RadialGradient(0,0,.55,0,0,1); g.add_color_stop_rgba(0,.72,.38,.28,.30); g.add_color_stop_rgba(1,.80,.45,.36,0); c.set_source(g); c.arc(0,0,1,0,7); c.fill(); c.restore()
        c.save(); s.poly(c,O); c.clip(); c.set_source_rgb(.982,.970,.958); c.paint(); (x,y),=Q([(671,430)]); r=64*k; c.save(); c.translate(x,y); c.scale(r,r); g=ca.RadialGradient(0,0,0,0,0,1.03)
        for t,a in((0,(.30,.18,.11)),(.55,(.33,.20,.12)),(.80,(.36,.22,.14)),(.93,(.15,.075,.05)),(.985,(.11,.055,.04))): g.add_color_stop_rgba(t,*a,1)
        g.add_color_stop_rgba(1,.11,.055,.04,0); c.set_source(g); c.arc(0,0,1.03,0,7); c.fill(); g=ca.LinearGradient(0,.95,0,-.75); g.add_color_stop_rgba(0,.07,.035,.03,.95); g.add_color_stop_rgba(.55,.07,.035,.03,.75); g.add_color_stop_rgba(1,.07,.035,.03,0); c.set_source(g); c.arc(0,0,.97,0,7); c.fill(); c.arc(0,.04,.60,0,7); c.set_source_rgb(.040,.024,.024); c.fill(); c.restore()
        g=ca.LinearGradient(0,cy_+.021,0,cy_+.004); g.add_color_stop_rgba(0,.14,.08,.10,.60); g.add_color_stop_rgba(.5,.24,.15,.18,.18); g.add_color_stop_rgba(1,.3,.2,.25,0); c.set_source(g); c.paint()
        for dx,dy,q,a in((-.40,.30,.155,.97),(.34,.40,.115,.80)): c.arc(x+dx*r,y+dy*r,q*r,0,7); c.set_source_rgba(1,.99,.96,a); c.fill()
        c.restore(); lo=Q(cat(np.array([(p[0],p[1],0) for p in [(602,461),(624,485),(655,496),(688,495),(716,488),(746,475),(773,455)]],float),40)[:,:2]); c.new_path(); c.move_to(*lo[0]); [c.line_to(*p) for p in lo[1:]]; c.set_line_width(.0008); c.set_source_rgba(.50,.27,.20,.38); c.stroke()
        U=cat(np.array([(597,408,0),(604,386,0),(622,362,0),(655,344,0),(700,336,0),(746,348,0),(777,382,0),(790,428,0)],float),60)[:,:2]; t=np.linspace(0,1,60); tn=unit(np.c_[np.gradient(U,axis=0),0*t])[:,:2]; nr=np.c_[tn[:,1],-tn[:,0]]; w=(4.+11.5*ss(.0,.45,t)*(1-.55*ss(.82,1.,t))); s.poly(c,Q(np.vstack([U-nr*2.5,(U+nr*w[:,None])[::-1]]))); c.set_source_rgb(.150,.075,.052); c.fill()
    def brow(s,c,sd,b):
        F=s.c; P=np.array(b)*[.01,1]; q=cat(np.c_[P,P[:,:1]*0],30)[:,:2]; t=np.linspace(0,1,30); tn=unit(np.gradient(q,axis=0)); nr=np.c_[-tn[:,1],tn[:,0]]*(1 if tn[0,0]>0 else -1); w=F['bw']*.001*np.sin(np.pi*np.clip(t*.84+.14,0,1))**.6*(1-.42*t); col=hx(F['bc']); a=np.vstack([q-nr*w[:,None]*.95,(q+nr*w[:,None])[::-1]]); s.poly(c,a); c.set_source_rgba(*col,.90); c.fill(); rg=np.random.default_rng(7)
        for _ in range(70):
            j=rg.integers(0,26); u=rg.uniform(-.95,.95); p=q[j]+nr[j]*w[j]*u; d=unit(tn[j]+nr[j]*(.55-.5*t[j])*(1 if u>-.3 else .3)); ln=rg.uniform(.0035,.0065); c.new_path(); c.move_to(*p); c.line_to(*(p+d*ln)); c.set_line_width(.0008); k=rg.uniform(.70,1.35); c.set_source_rgba(*np.clip(col*k,0,1),.55); c.stroke()
    def smile(s,c):
        P=np.array(s.c.get('shut') or s.c['m'])*[.01,1]; q=cat(np.c_[P,P[:,:1]*0],44)[:,:2]
        if s.c.get('own'): # 原来的嘴线很淡，嘴角收细
            t=np.linspace(-1,1,44); w=.00105*(1-np.abs(t)**3*.75); nr=np.array([0,1.]); s.poly(c,np.vstack([q-nr*w[:,None],(q+nr*w[:,None]*.6)[::-1]])); c.set_source_rgba(.60,.33,.27,.80); c.fill(); return
        m,h=(q[0,0]+q[-1,0])/2,(q[-1,0]-q[0,0])/2; low=q[:,1].min(); c.save(); c.translate(m,low-.0042); c.scale(h*.56,.0058); g=ca.RadialGradient(0,0,0,0,0,1); al_=.80 if s.c['lash']==3 else .50; g.add_color_stop_rgba(0,.90,.42,.38,al_); g.add_color_stop_rgba(.5,.90,.43,.39,al_*.6); g.add_color_stop_rgba(1,.90,.45,.40,0); c.set_source(g); c.arc(0,0,1,0,7); c.fill(); c.restore()
        t=np.linspace(-1,1,44); w=.00125*(1-np.abs(t)**5*.55); nr=np.array([0,1.]); s.poly(c,np.vstack([q-nr*w[:,None],(q+nr*w[:,None]*.6)[::-1]])); c.set_source_rgba(.56,.20,.17,.92); c.fill()
        for p in(q[0],q[-1]): c.save(); c.translate(*p); c.scale(.0030,.0030); g=ca.RadialGradient(0,0,0,0,0,1); g.add_color_stop_rgba(0,.60,.24,.20,.65); g.add_color_stop_rgba(1,.75,.4,.35,0); c.set_source(g); c.arc(0,0,1,0,7); c.fill(); c.restore()
    def openm(s,c):
        F=s.c; O=s.mpoly(); n=33; top=O[:n]; yc,yt,yb=F['my']; a,b=F['mx'][0]*.01,F['mx'][1]*.01; m,h=(a+b)/2,(b-a)/2
        # 嘴唇外面一圈暖色
        c.save(); s.poly(c,O); c.set_line_width(.0060); c.set_source_rgba(.86,.40,.34,.28); c.stroke(); s.poly(c,O); c.set_line_width(.0028); c.set_source_rgba(.62,.22,.18,.75); c.stroke(); c.restore()
        c.save(); s.poly(c,O); c.clip(); g=ca.LinearGradient(0,yt,0,yb); g.add_color_stop_rgb(0,.20,.035,.05); g.add_color_stop_rgb(1,.46,.10,.11); c.set_source(g); c.paint(); H=yt-yb
        if F['mouth']=='open':
            c.save(); c.translate(m,yb+H*.02); c.scale(h*.60,H*.42); g=ca.RadialGradient(0,.35,.1,0,0,1); g.add_color_stop_rgb(0,.95,.50,.47); g.add_color_stop_rgb(1,.80,.32,.31); c.set_source(g); c.arc(0,0,1,0,7); c.fill(); c.restore(); tb=H*.30
            t=np.linspace(-1,1,n); u=top+[0,.002]; d=np.c_[top[:,0]*.0+m+(top[:,0]-m)*.86,top[:,1]-tb*np.clip(1-np.abs(t)**6,0,1)**.5]; 
        else: # 露齿笑：整排牙
            t=np.linspace(-1,1,n); u=top+[0,.002]; lo=np.interp(top[:,0],O[n:][::-1][:,0],O[n:][::-1][:,1]); d=np.c_[top[:,0],lo+.0011]
        s.poly(c,np.vstack([u,d[::-1]])); c.set_source_rgb(.975,.955,.925); c.fill_preserve(); g=ca.LinearGradient(0,yt+.001,0,yt-H*.34); g.add_color_stop_rgba(0,.55,.30,.30,.55); g.add_color_stop_rgba(1,.8,.6,.6,0); c.set_source(g); c.fill()
        if F['mouth']=='grin':
            for x in np.linspace(-.72,.72,7): X=m+x*h; c.move_to(X,yt+.003); c.line_to(X,yb+.001); c.set_line_width(.00055); c.set_source_rgba(.55,.42,.40,.30); c.stroke()
        g=ca.LinearGradient(a,0,b,0); g.add_color_stop_rgba(0,.16,.03,.04,.85); g.add_color_stop_rgba(.13,.2,.05,.06,0); g.add_color_stop_rgba(.87,.2,.05,.06,0); g.add_color_stop_rgba(1,.16,.03,.04,.85); c.set_source(g); c.paint(); c.restore()
        c.save(); c.translate(m,yb-.0050); c.scale(h*.50,.0040); g=ca.RadialGradient(0,0,0,0,0,1); g.add_color_stop_rgba(0,.78,.36,.30,.34); g.add_color_stop_rgba(1,.8,.4,.35,0); c.set_source(g); c.arc(0,0,1,0,7); c.fill(); c.restore()
    # ---------- 网格 ----------
    def at(s,x,y,Z=None): u,v=s.px(np.asarray(x,float),np.asarray(y,float)); return samp((s.Zp if Z is None else Z).astype(np.float32)[...,None],u/SZ,v/SZ)[:,0]
    def nrm(s,x,y,sg=5):
        if not hasattr(s,'G'): z=cv2.GaussianBlur(s.Zp,(0,0),sg); gy,gx=np.gradient(z,1/PPM); s.G=(-gx,gy) # y 朝上，行朝下
        return unit(np.c_[s.at(x,y,s.G[0]),s.at(x,y,s.G[1]),np.ones(len(x))])
    def mesh(s,step=9,tri=2600):
        g=np.arange(0,SZ,step); X,Y=np.meshgrid(g,g); M=s.M[Y,X]; ix=-np.ones(M.shape,int); ix[M]=np.arange(M.sum()); a,b,c,d=ix[:-1,:-1],ix[:-1,1:],ix[1:,:-1],ix[1:,1:]; k=(a>=0)&(b>=0)&(c>=0)&(d>=0); f=np.concatenate([np.stack([a[k],c[k],b[k]],-1),np.stack([b[k],c[k],d[k]],-1)]); x=(X[M]+.5)/PPM+s.x0; y=s.y1-(Y[M]+.5)/PPM; v=np.c_[x,y,s.at(x,y)].astype(np.float32)
        u=np.unique(f); re=-np.ones(len(v),int); re[u]=np.arange(len(u)); v,f=v[u],re[f].astype(np.int32)
        if tri<len(f): v,f=fs.simplify(v,f,target_reduction=1-tri/len(f),agg=2); f=np.asarray(f,np.int32); v=np.asarray(v,np.float32)
        v[:,2]=s.at(v[:,0],v[:,1]); n=s.nrm(v[:,0],v[:,1]); f=fixw(v,f,n); U,W=s.px(v[:,0],v[:,1]); return v,n.astype(np.float32),f,np.c_[U/SZ,W/SZ].astype(np.float32)
    def lids(s):
        out=[]
        for k,(sd,e) in enumerate(((-1,s.c['eR']),(1,s.c['eL']))):
            nu,nv=17,9; t=np.linspace(-1,1,nu); X=e[0]*.01+t*(e[2]*.01+.0030+(.0060 if s.c['lash']==3 else 0)*(t*sd>0)*np.abs(t)**2); p=2.15; f=np.clip(1-np.abs(t/1.012)**p,0,1)**(1/p); top=e[1]+(e[3]*.001*s.c.get('up',.90)+(.0088 if s.c.get('own') else .0048))*f; bot=e[1]-(e[4]*.001+.0006)*f*.96; q=np.linspace(0,1,nv)[:,None]; YC=top+(bot-top)*q; XX=np.broadcast_to(X,YC.shape); YO=np.broadcast_to(top,YC.shape)
            P=lambda Y_,h:np.c_[XX.ravel(),Y_.ravel(),s.at(XX.ravel(),Y_.ravel())+h]; zs=lambda Y_:s.at(XX.ravel(),Y_.ravel()); z0,z1=zs(YO),zs(YC); up_=np.max([zs(YO+(YC-YO)*t_)-(z0+(z1-z0)*t_) for t_ in np.linspace(0,1,11)],0).reshape(YC.shape); up_=np.maximum(cv2.GaussianBlur(np.clip(up_,0,.004).astype(np.float32),(0,0),1.2),up_).ravel()+.0022; cl=P(YC,up_); op=P(YO,up_); # 睁开时收成一条线（面积为零，看不见），合上时一路贴着眼睛外面滑，不穿进去
            n=s.nrm(XX.ravel(),YC.ravel()); i=np.arange(nv-1)[:,None]*nu+np.arange(nu-1)[None]; f=np.concatenate([np.stack([i,i+nu,i+nu+1],-1).reshape(-1,3),np.stack([i,i+nu+1,i+1],-1).reshape(-1,3)]).astype(np.int32); f=fixw(cl.astype(np.float32),f,n); x0=8 if k==0 else SZ-72; uv=np.c_[(x0+4+56*(np.tile(t,nv)*.5+.5))/SZ,(SZ-126+116*np.repeat(q.ravel(),nu))/SZ]; out.append((op.astype(np.float32),n.astype(np.float32),f,uv.astype(np.float32),cl.astype(np.float32)))
        v=np.vstack([a[0] for a in out]); m=np.vstack([a[4] for a in out]); return v,np.vstack([a[1] for a in out]),np.vstack([out[0][2],out[1][2]+len(out[0][0])]),np.vstack([a[3] for a in out]),m
    def drop(s):
        "原来的脸要拆掉的三角形：正投影落在面片里、贴着脸的（睫毛、嘴里的碎面也算）"
        o=s.o; P=o.P; x,y=P[:,0],P[:,1]; u,v=s.px(x,y); iu,iv=np.clip(u.astype(int),0,SZ-1),np.clip(v.astype(int),0,SZ-1); inb=(u>0)&(u<SZ)&(v>0)&(v<SZ); D=np.where(inb,s.D[iv,iu],0); z=s.Zs[iv,iu]; dz=P[:,2]-z; F=o.F; ins=(D[F]>.0022).all(1); d=dz[F]; e=np.minimum(s.ell(s.c['eL'],1.55)[iv,iu],s.ell(s.c['eR'],1.55)[iv,iu]); ie=(np.where(inb,e,9)[F]<1).all(1); bm=np.zeros((SZ,SZ),np.uint8)
        for b in('bL','bR'):
            if b in s.c: Q_=np.array(s.c[b])*[.01,1]; q=cat(np.c_[Q_,Q_[:,:1]*0],24)[:,:2]; X_,Y_=s.px(q[:,0],q[:,1]); cv2.polylines(bm,[np.c_[X_,Y_].round().astype(np.int32)],False,1,int(s.c['bw']*.001*4.2*PPM))
        br=np.where(inb,bm[iv,iu],0)[F].all(1); mo=np.where(inb,s.mouthmask(.005)[iv,iu],0)[F].all(1)
        skin=~s.hair; k=ins&skin&(d.max(1)<.006)&(d.min(1)>-.012); cn=P[F].mean(1); cu,cv_=s.px(cn[:,0],cn[:,1]); cu,cv_=np.clip(cu.astype(int),0,SZ-1),np.clip(cv_.astype(int),0,SZ-1); cd=s.D[cv_,cu]; cz=cn[:,2]-s.Zs[cv_,cu]; k|=(cd>.0028)&skin&(cz<.0085)&(cz>-.012)&(D[F].min(1)>.0024); k|=(cd>.004)&(cz<.0008)&(cz>-.012)&(d.max(1)<.0025)&(D[F].min(1)>.0024); k|=ins&ie&(d.max(1)<.013)&(d.min(1)>-.012); k|=ins&br&(d.max(1)<.0055)&(d.min(1)>-.012); k|=mo&(d.max(1)<.006)&(d.min(1)>-.05); k&=~((cn[:,1]<s.c['y0']+.011)&skin&(np.abs(cz)<.012)); return k
