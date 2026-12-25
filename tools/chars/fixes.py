"""每个人自己的修法。"""
from fixup import *; from emblems import *; from cloth import tone, plain, weave, buckle; from people import camo
sat=lambda c:c.max(-1)-c.min(-1)
def zipper(col,n,teeth='f7f0dc'):
    a,b=hx(col),hx(teeth)
    def f(q): t,u=q.st[:,0],q.st[:,1]*6; c=np.tile(a,(len(t),1)); mid=(u>2.05)&(u<2.95)|((u>1.6)&(u<3.4)&False); k=np.sin(t*n*6.283)>-.1; c=np.where((mid&k)[:,None],b,c); return c*np.where(mid&~k,.55,1)[:,None],np.where(mid,.45,.75)
    return f
def shade(P,N,c,m,col,mean=None):
    "换成 col 的颜色，保留原来的明暗褶皱"
    l=luma(c); q=np.median(l[m]) if m.any() else .5; return m.astype(float),np.clip(hx(col)*(l/max(q,.05))[:,None]**.85,0,1)
def fil(s,g,lo,hi,h,tri,paint,W=None,name='fill',dens=.6,**k):
    v,n,f=g.mesh(lo,hi,h,tri=tri); s.add(part(name,((v+[s.x0,0,0]).astype(np.float32),n,f),paint,W or s.r.body(),dens=dens,**k))
def tangtuan():
    s=Fix('tangtuan'); o=s.o; x0_=s.x0; P_=s.cen; s.lab[(luma(s.col)<.45)&(P_[:,1]>1.15)&(P_[:,1]<1.235)&(P_[:,2]>.0)&(np.abs(P_[:,0]-x0_)<.128)&(s.rad(P_)[0]>.05)&(s.col[:,0]>s.col[:,1])]=SKN; s.snap(); s.kill(o.prim>=2); s.cheeks(); s.matte(cloth=.84); s.smooth_skin(); K=['5d6a39','3b4626','93855a','5b422e']; x0=s.x0
    g=S(); g.loft([(.742,0,.030,.150,.085,2.4),(.80,0,.030,.152,.088,2.4),(.90,0,.028,.153,.086,2.4),(1.0,0,.022,.150,.078,2.4),(1.075,0,.012,.120,.060,2.2)],cap=.02); fil(s,g,(-.17,.73,-.07),(.17,1.09,.13),.006,700,lambda q:(tone(q,camo(q.P,K)),.86))
    pou=lambda P:(P[:,2]>.160)&(np.abs(P[:,0]-x0)<.115)&(P[:,1]>.795)&(P[:,1]<.938)
    s.paint(lambda P,N,c:shade(P,N,c,pou(P)&(P[:,2]>.172)&(P[:,1]>.866)&(P[:,1]<.932),'a8702f'))
    s.paint(lambda P,N,c:shade(P,N,c,pou(P)&(P[:,1]<=.868),'7d7143'))
    s.paint(lambda P,N,c:(((np.abs(P[:,0]-x0)<.155)&(P[:,1]>.80)&(P[:,1]<1.045)&(P[:,2]>.055)&~pou(P)).astype(float),np.clip(c*[1.16,1.10,1.02]+.015,0,1)))
    for x,d,sh in((-.0745,compass(),circle),(.000,star,starshape),(.076,knot,circle)): s.decal(d,sh,x0+x,.904,.0185,lift=.0014)
    return s
def hanhan():
    s=base('hanhan'); c=s.col; m=(s.lab!=SKN)&(s.cen[:,1]>1.0)&(sat(c)<.12)&(luma(c)>.45)&~((np.abs(s.cen[:,0]-s.x0)<.09)&(s.cen[:,2]>-.02)&(s.cen[:,1]<1.15)); s.lab[m]=HAIR; s.eyekill(1.45); s.snap(); s.matte(cloth=.88,hair=.66); s.neckfix(1.068,1.10,lambda c:(c[:,2]>c[:,1]*1.5)&(c[:,0]>.45),'f3f1ee',ylow=.07); s.smooth_skin()
    s.regroup(['34333f','a452cf'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.68)&(P[:,1]<1.16)&(P[:,2]<-.045),h=.003); return s
def jiaxun():
    s=base('jiaxun'); x0=s.x0; o=s.o; s.matte(); s.smooth_skin()
    s.cheeks(); zl=[(-.044,.945),(-.045,.86),(-.055,.76),(-.066,.66),(-.071,.612)]; zr=[(.042,.945),(.045,.86),(.053,.76),(.066,.66),(.073,.612)]; e=lambda y,z:np.interp(y,[p[1] for p in z[::-1]],[p[0] for p in z[::-1]])
    white=lambda c:(luma(c)>.62)&(sat(c)<.24)
    tee=lambda P:(P[:,2]>.0)&(P[:,0]>e(P[:,1],zl)+.004)&(P[:,0]<e(P[:,1],zr)-.004)&(P[:,1]>.612)&(P[:,1]<.988)
    s.refill(lambda P,N,c,L:tee(P)&(~white(c)),lambda P,N,c,L:white(c)&(P[:,1]<.99)&(P[:,1]>.6)&(P[:,2]>0),h=.012)
    grn=lambda c:(c[:,1]>c[:,0]*1.12)&(c[:,1]>c[:,2]*1.12)
    s.regroup(['3d6b35','e0a030','3a2a2c','f1e8dc'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.60)&(P[:,1]<1.02)&(np.abs(P[:,0]-x0)<.21),h=.0026)
    s.regroup(['3b3438','e0a030'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.16)&(P[:,1]<.60),h=.0026)
    for z in(zl,zr): s.ribbon([(x+x0*0,y) for x,y in z],.0115,.0028,zipper('e2a531',70),dens=1.1)
    s.neckfix(.974,1.0,grn,'f3ebe0',ylow=.075); s.decal(bear('a5632f',clover=True),bearshape,x0-.002,.835,.031,lift=.0013,keep=tee(s.cen)&(s.fn[:,2]>.2)); return s
def paipai():
    s=base('paipai'); x0=s.x0; s.matte(); s.smooth_skin(); s.opt['dropCharm']=True
    pink=lambda c:(c[:,0]>.6)&(c[:,0]-c[:,1]>.2)&(c[:,2]>c[:,1]*.92)
    s.regroup(['ee8ca0','a27a52','f3eee6'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.60)&(P[:,1]<.975)&(np.abs(P[:,0]-x0)<.33),h=.0026)
    s.paint(lambda P,N,c:((pink(c)&(P[:,1]<.612)&(P[:,1]>.12)).astype(float)*.9,np.clip(c*[.93,.80,.86],0,1)))
    # 挂件：自己设计的小蘑菇，贴着背包侧面
    g=S(); C=np.array([-.158,.600,-.118]); cp=S(); cp.ell(C+[0,.018,0],(.036,.030,.034),k=0); cp.plane((0,-1,0),-(C[1]+.010),comb=2,k=.008); bd=S(); bd.ell(C+[0,-.012,0],(.0235,.028,.0225)); W=s.r.rigid('Spine2')
    def cap(q): p=q.P-C-[s.x0,0,0]; r=np.tile(hx('f26d7e'),(len(p),1)); dots=[(-.034,.026,.006),(-.012,.046,.006),(-.018,.030,.030),(-.018,.030,-.022),(.012,.044,-.004),(.024,.028,.018),(.022,.030,-.020),(.004,.030,.032)]; d=np.min([np.linalg.norm(p-np.array(a),axis=1)/w for a,w in zip(dots,(.0085,.0075,.0075,.0075,.008,.007,.007,.0075))],0); r=mixc(r,hx('fff6ea'),ss(1.05,.95,d)); return mixc(r,hx('ffe3cf'),ss(.0125,.0105,p[:,1])),.62
    def bod(q):
        p=q.P-C-[s.x0,0,0]; r=np.tile(hx('fff1dd'),(len(p),1)); u,v=p[:,2],p[:,1]; f=p[:,0]<0
        for a in(-.009,.009): r=mixc(r,hx('2e1c18'),f*ss(.0036,.0028,np.hypot(u-a,v+.010))); r=mixc(r,hx('f59a92'),f*.7*ss(.0040,.0022,np.hypot(u-a*1.65,v+.0165)))
        sm=np.abs(v+.0165+np.sqrt(np.maximum(.0045**2-u**2,0))*.6); return mixc(r,hx('2e1c18'),f*(np.abs(u)<.0045)*ss(.0011,.0006,sm)),.62
    for q,pp,t in((cp,cap,420),(bd,bod,320)): v,n,f=q.mesh(C-.05,C+.06,.003,tri=t); s.add(part('charm',((v+[s.x0,0,0]).astype(np.float32),n,f),pp,W,dens=1.2,mat='plain'))
    r=[(C[0]+.002,C[1]+.046,C[2]),(C[0]+.010,C[1]+.066,C[2]+.002),(C[0]+.026,C[1]+.084,C[2]+.004)]; Q=cat(np.array(r),8)+[s.x0,0,0]; s.add(part('cord',sweep(Q,ring(6),.0024,.0024,(0,0,1)),plain('b98a4a',.5),W,dens=.5)); return s
def youyou():
    s=Fix('youyou'); x0=s.x0; c=s.col; P=s.cen; r=s.rr; red=lambda c:(c[...,0]>.42)&(c[...,1]<c[...,0]*.42)&(c[...,2]<c[...,0]*.42)
    tan=(~red(c))&(c[:,0]>c[:,1])&(c[:,1]>c[:,2])&(P[:,1]>.848)&(r>.082)&(c[:,0]<.74)&~isskin(c); s.lab[tan]=HAIR
    st=(P[:,1]>.848)&(P[:,1]<.905)&(r>.095)&~red(c)&(s.lab!=HAIR)&(np.abs(P[:,0]-x0)>.09); s.lab[st]=HAIR; s.kill((s.lab==CLO)&(P[:,1]>.871)&(P[:,2]<.03)&(np.abs(P[:,0]-x0)<.11)); s.kill((s.lab!=SKN)&(P[:,1]>.846)&(P[:,1]<.890)&(P[:,2]<.022)&(r<.096)&((s.lab!=HAIR)|(r<.075))); s.snap(); s.refill(lambda P,N,c,L:(L==HAIR)&(P[:,1]<.93)&(P[:,1]>.80)&(np.abs(P[:,0]-x0)>.085)&(luma(c)>.27),lambda P,N,c,L:(L==HAIR)&(P[:,1]>.90)&(luma(c)<.27)&(luma(c)>.12),h=.02,flat=False); s.matte(); s.neckfix(.820,.85,red,'f7f4ee',ylow=.07); s.smooth_skin()
    R=lambda P,N,c,L:red(c)&(P[:,1]>.7)
    s.refill(lambda P,N,c,L:(P[:,2]>0)&~red(c)&((np.hypot(P[:,0]-x0,P[:,1]-.768)<.029)|(np.hypot(np.abs(P[:,0]-x0)-.054,(P[:,1]-.768))<.020)),R,h=.010)
    s.refill(lambda P,N,c,L:(P[:,2]<0)&~red(c)&(np.hypot(np.abs(P[:,0]-x0)-.031,P[:,1]-.806)<.014),R,h=.010)
    s.refill(lambda P,N,c,L:(L==CLO)&(P[:,1]>.835)&~red(c)&(s.rad(P)[0]<.125)&((P[:,2]<.06)|(s.rad(P)[0]>.05))&((s.rad(P)[1]*N[:,[0,2]]).sum(1)<.25),R,h=.012)
    nz=s.r.j['Neck'][2]; g=S(); g.cone((0,.79,nz+.004),(0,.905,nz+.010),.037,.036); fil(s,g,(-.06,.79,-.05),(.06,.91,.09),.004,260,lambda q:(np.tile(s.f.skinm,(len(q.P),1)),.62),s.r.mix(lambda P:dict(Neck=.6+0*P[:,0],Spine2=.4*ss(.86,.82,P[:,1])+1e-3,Head=.6*ss(.85,.90,P[:,1]))),mat='skin',ao=.3)
    h=S(); h.loft([(.800,0,-.030,.080,.060),(.835,0,-.034,.088,.070),(.874,0,-.036,.093,.076)],cap=.010); h.loft([(.815,0,-.022,.066,.052),(.850,0,-.030,.080,.062),(.90,0,-.034,.086,.069)],comb=1,k=.006,cap=.02); fil(s,h,(-.1,.79,-.12),(.1,.885,.05),.004,420,lambda q:(tone(q,hx('c9301f')),.88),s.r.rigid('Spine2'))
    k=S(); k.ell((0,.905,-.040),(.078,.040,.058)); fil(s,k,(-.09,.86,-.11),(.09,.95,.03),.005,240,lambda q:(hx('3a2318')*(.9+.25*noise(q.P*[1,.3,1],300))[:,None],.6),s.r.rigid('Head'),name='nape')
    s.regroup(['d8321f','a37a2a','4e3626'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.66)&(P[:,1]<.86)&(P[:,2]>-.02)&(np.abs(P[:,0]-x0)>.040)&(np.abs(P[:,0]-x0)<.15),h=.0028)
    s.decal(compass(),circle,x0,.752,.0215,lift=.0016,keep=red(s.col)|((s.cen[:,1]>.735)&(np.hypot(s.cen[:,0]-x0,s.cen[:,1]-.768)<.026))); return s
def oudi():
    s=Fix('oudi'); x0=s.x0; P=s.cen; c=s.col; grn=lambda c:(c[...,1]>c[...,0]*1.15)&(c[...,1]>c[...,2]*1.3)
    head=(s.lab!=SKN)&(~ishair(c))&(P[:,1]>.879); e=np.minimum(s.f.ell(s.c['eL'],2.0),s.f.ell(s.c['eR'],2.0)); u,v=s.f.px(P[:,0],P[:,1]); iu,iv=np.clip(u.astype(int),0,SZ-1),np.clip(v.astype(int),0,SZ-1); ey=(u>0)&(u<SZ)&(v>0)&(v<SZ)&(e[iv,iu]<1)&(np.abs(P[:,2]-s.f.Zs[iv,iu])<.03)&~isskin(c)&(s.f.D[iv,iu]>.001); s.kill(ey); head&=~ey; s.kill((P[:,1]>.866)&(P[:,1]<.95)&(P[:,0]-x0>.05)&(P[:,0]-x0<.15)&(P[:,2]>-.05)&(P[:,2]<.06)&(s.lab!=SKN)&(~ishair(c)|(c[:,1]>c[:,0]*.85))); s.kill(head&((sat(c)>.22)|(luma(c)>.5)|(c[:,2]>c[:,0]*.98)|(c[:,1]>c[:,0]*1.02)))
    box=lambda sg,a=0.:((P[:,0]-x0)*sg>.045-a)&((P[:,0]-x0)*sg<.275+a)&(P[:,1]>.755-a)&(P[:,1]<.90)&(s.lab!=HAIR)&(s.lab!=SKN); bad=s.far(box(-1,.05),box(1),.0045)&(P[:,2]>-.055); leaf=((P[:,0]-x0)>.066)&((P[:,0]-x0)<.158)&(P[:,1]>.798)&(P[:,1]<.90)&(s.lab!=HAIR)&(s.lab!=SKN)&(P[:,2]>-.05); s.mirror(box(-1)&grn(c)&(P[:,2]>-.056)&(P[:,1]>.785)&((P[:,0]-x0)>-.165),bad|leaf)
    s.cheeks(); s.snap(); s.matte(); s.smooth_skin(); zl=[(-.038,.815),(-.042,.76),(-.047,.68),(-.056,.60),(-.068,.535)]; zr=[(.034,.815),(.036,.76),(.040,.68),(.052,.60),(.070,.535)]; f=lambda y,z:np.interp(y,[p[1] for p in z[::-1]],[p[0] for p in z[::-1]])
    tee=lambda P:(P[:,2]>0)&(P[:,0]>f(P[:,1],zl)+.004)&(P[:,0]<f(P[:,1],zr)-.004)&(P[:,1]>.533)&(P[:,1]<.808); wh=lambda c:(luma(c)>.78)&(sat(c)<.12)
    s.refill(lambda P,N,c,L:tee(P)&~wh(c),lambda P,N,c,L:wh(c)&(P[:,2]>0)&(P[:,1]>.5)&(P[:,1]<.83),h=.014)
    coat=lambda P,c:(P[:,1]>.53)&(P[:,1]<.885)&(P[:,2]>-.05)&(np.abs(P[:,0]-x0)<.34)
    s.refill(lambda P,N,c,L:(L==CLO)&coat(P,c)&~tee(P)&~grn(c)&(((c[:,0]>.55)&(c[:,2]<.45)&(c[:,1]>.33))|(luma(c)>.62)),lambda P,N,c,L:grn(c)&(P[:,1]>.53),h=.010)
    s.refill(lambda P,N,c,L:(L!=SKN)&(P[:,1]<.88)&(P[:,1]>.838)&(s.rad(P)[0]<.14)&~grn(c)&((s.rad(P)[1]*N[:,[0,2]]).sum(1)<.3),lambda P,N,c,L:grn(c)&(P[:,1]>.80),h=.012)
    s.regroup(['34a025','6a4228','4a4348','fafaf6'],lambda P,N,c,L:(L==CLO)&(P[:,1]>.53)&(P[:,1]<.885)&(P[:,2]>-.03),h=.0026)
    for z in(zl,zr): s.ribbon([(x+x0,y) for x,y in z],.0105,.0028,zipper('f2b13a',60),dens=1.1)
    s.neckfix(.836,.862,grn,'fafaf6',ylow=.055,rib='3a9c30'); s.decal(ball,circle,x0-.002,.715,.0315,lift=.0014,keep=tee(s.cen)&(s.fn[:,2]>.2)); return s
def jiashuo():
    s=Fix('jiashuo'); x0=s.x0; P=s.cen; c=s.col; s.cheeks(); s.snap(); s.matte(); s.smooth_skin(); yel=lambda c:(c[:,0]>.72)&(c[:,1]>.5)&(c[:,2]<.45); navy=lambda c:(c[:,2]>c[:,0]*1.15)&(luma(c)<.35); s.neckfix(.664,.69,yel,'f7f4ee',ylow=.05,rn=.060)
    s.refill(lambda P,N,c,L:(L!=SKN)&(P[:,1]>.655)&(P[:,1]<.735)&(s.rad(P)[0]<.125)&~yel(c)&~((np.abs(P[:,0]-x0)>.05)&(P[:,2]>.03)&navy(c))&~((luma(c)>.8)&(sat(c)<.15)&(np.abs(P[:,0]-x0)<.045)&(P[:,2]>0)),lambda P,N,c,L:yel(c)&(P[:,1]>.6),h=.012)
    s.regroup(['f0c02a','232a55'],lambda P,N,c,L:(P[:,1]>.40)&(P[:,1]<.70)&(P[:,2]>-.02)&(np.abs(P[:,0]-x0)<.16)&(yel(c)|navy(c)),h=.003)
    s.refill(lambda P,N,c,L:(P[:,0]-x0>.10)&(P[:,2]<.035)&(P[:,2]>-.18)&(P[:,1]>.40)&(P[:,1]<.60)&~navy(c)&(N[:,0]>-.2)&(P[:,0]-x0<.185),lambda P,N,c,L:navy(c)&(P[:,2]<0),h=.012)
    s.refill(lambda P,N,c,L:(P[:,2]>0)&(np.hypot((P[:,0]-x0),(P[:,1]-.578))<.046)&~yel(c),lambda P,N,c,L:yel(c)&(P[:,2]>0),h=.012); s.decal(bear('8f4f24'),bearshape,x0,.578,.040,lift=.0018)
    return s
ALL=dict(tangtuan=tangtuan,hanhan=hanhan,jiaxun=jiaxun,paipai=paipai,youyou=youyou,oudi=oudi,jiashuo=jiashuo)
from cloth import Body
from head import Hair
def grid_mesh(P,close=True,flipn=False):
    "P: (行, 列, 3) 的面；close=列首尾相接"
    a,b=P.shape[:2]; v=P.reshape(-1,3); j=np.arange(b if close else b-1); i=np.arange(a-1)[:,None]*b; q=i+j[None]; r=i+((j+1)%b)[None]; f=np.concatenate([np.stack([q,r,r+b],-1).reshape(-1,3),np.stack([q,r+b,q+b],-1).reshape(-1,3)]).astype(np.int32); f=f[:,::-1].copy() if flipn else f; n=normals(v,f); st=np.c_[np.repeat(np.linspace(0,1,a),b),np.tile(np.arange(b)/(b if close else b-1),a)]; return v.astype(np.float32),n.astype(np.float32),f,st
def beibei():
    s=Fix('beibei'); o=s.o; x0=s.x0; P,c=s.cen,s.col; x,y,z=P[:,0]-x0,P[:,1],P[:,2]; BL='7f9fee'; 
    piano=(x>.066)&(x<.158)&(y>.538)&(y<.672)&(z>.118); bunny=(x>.128)&(x<.235)&(y>.530)&(y<.715)&(z>.055)&(z<.17)&(luma(c)>.45)
    sk=isskin(c); beret=(y>1.0)&(c[:,2]>c[:,0]*1.1); head=(y>.925); legs=(y<.60)&sk&(np.abs(x)<.13); shoes=y<.215; hands=(np.abs(x)>.300)&(y>.78)&sk; hair=(s.lab==HAIR)|(ishair(c)&(y>.58))
    keephair=hair&(((y>.985)&((z>.050)|(y>1.10+.62*(z-.0))))|((z>.075)&(y>.86)&(np.abs(x)<.125))|((y>.925)&(z>.03)&(np.abs(x)<.125)))
    # 兔子头上多出来的第三片耳朵
    s.keep&=(piano|bunny|(head&~hair&(s.lab!=CLO))|beret|((y>1.06)&~hair)|legs|shoes|hands|keephair); s.kill((s.lab==CLO)&(y>.86)&(y<1.02)&~keephair&~sk)
    s.snap(); s.matte(cloth=.88)
    for m in(1,): 
        if (m,'map') in o.im: pass
    s.smooth_skin(); b=Body(s.r); W=s.r.body(); add=lambda name,g,lo,hi,h,tri,pf,Wt=None,**k:s.add(part(name,(lambda q:((q[0]+[x0,0,0]).astype(np.float32),q[1],q[2]))(g.mesh(lo,hi,h,tri=tri)),(lambda f:(lambda q:(setattr(q,'P',q.P-[x0,0,0]),f(q))[1]))(pf),Wt or W,**k))
    sy,sz=b.sh[1],b.sh[2]; nz=s.r.j['Neck'][2]
    # 脖子和内搭
    g=S(); g.cone((0,.835,nz+.006),(0,.965,nz+.012),.040,.036); add('neck',g,(-.06,.83,-.04),(.06,.95,.09),.004,300,lambda q:(np.tile(s.f.skinm*.97,(len(q.P),1)),.62),s.r.mix(lambda P:dict(Neck=.7+0*P[:,0],Head=.7*ss(.90,.95,P[:,1]),Spine2=.7*ss(.88,.85,P[:,1])+1e-3)),mat='skin',ao=.5)
    # 开衫
    sec=[(.632,.108,.092,.056),(.70,.103,.088,.056),(.78,.099,.080,.052),(.835,.088,.066,.044),(.872,.060,.050,.034),(.892,.047,.045,.031)]; slv=[(.055,.044,.043),(.115,.042,.041),(.20,.039,.039),(.235,.037,.039),(.30,.038,.039),(.332,.036,.036),(.345,.027,.028)]
    g=b.top(sec,slv,k=.035); b.sleeve_folds(g,.13,.32,.0026,6,5,.038); b.body_folds(g,[[(.095,.74,.0),(.085,.72,.09),(.06,.71,.12)],[(.07,.83,.09),(.085,.80,.08),(.09,.77,.05)]],.0022); full=S(); full.o=list(g.o)
    op=np.array([(-.026,.93),(.026,.93),(.030,.80),(.038,.70),(.046,.60),(-.046,.60),(-.038,.70),(-.030,.80)]); g.ext(op,.10,.004,k=.006,comb=1,c=(0,0,.165))
    kn=lambda P:np.sin(P[:,0]*900)*np.sin(P[:,1]*900)*.00018
    def card(q):
        r=tone(q,hx(BL),.04); P=q.P; e=np.abs(np.abs(P[:,0])-np.interp(P[:,1],[.60,.70,.80,.93],[.046,.038,.030,.026])); f=(P[:,2]>.05)&(np.abs(P[:,0])<.09); r=mixc(r,hx('a9c0f7'),f*ss(.0125,.0115,e)); r=mixc(r,[.25,.33,.62],f*.35*ss(.0012,.0004,np.abs(e-.0125))); r=mixc(r,hx('a9c0f7'),ss(.650,.6485,P[:,1])); r=mixc(r,[.25,.33,.62],.3*ss(.0014,.0004,np.abs(P[:,1]-.650))); ax=np.abs(P[:,0]); r=mixc(r,hx('a9c0f7'),ss(.322,.3235,ax)); r=mixc(r,[.25,.33,.62],.3*ss(.0014,.0004,np.abs(ax-.322)))
        pk=(P[:,2]>.05); u=np.maximum(np.abs(ax-.070)/.019,np.abs(P[:,1]-.690)/.017); r=mixc(r,[.25,.33,.62],pk*.30*ss(.09,.03,np.abs(u-1))); return r,.9
    def cb(q): P=q.P; rib=((P[:,1]<.650)|(np.abs(P[:,0])>.322)); a=np.where(np.abs(P[:,0])>.3,np.arctan2(P[:,1]-sy,P[:,2]-sz)*18,np.arctan2(P[:,0],P[:,2]-.05)*46); return np.where(rib,np.sin(a)*.0006,kn(P))
    add('card',g,(-.37,.615,-.06),(.37,.91,.17),.0042,3000,card,dens=.85,bump=cb)
    # 连衣裙上身（开衫里面）
    d=S(); d.loft([(y_,cz*0,cz,rx-.007,rz-.007,2.3) for y_,rx,rz,cz in sec],cap=.012)
    A,B,C_=hx('fbfcff'),hx('8fb0f2'),hx('5f86de')
    def ging(u,v,w=.0135): e=lambda t:ss(-.10,.10,np.sin(t*np.pi/w)); a,b_=e(u),e(v); return A*((1-a)*(1-b_))[:,None]+B*(a*(1-b_)+b_*(1-a))[:,None]+C_*(a*b_)[:,None]
    add('bodice',d,(-.12,.62,-.05),(.12,.90,.16),.005,520,lambda q:(ging(q.P[:,0],q.P[:,1])*(1+.04*(noise(q.P,300)-.5))[:,None],.9),dens=.9)
    # 娃娃领：贴着开衫，前面分两片
    top=S(); top.o=list(full.o); top.off(.003); n=61; m=9; rows=[]
    for sg in(1,-1):
        th=np.linspace(4,178,n); G=[]
        for k in range(m):
            t=k/(m-1); w=.045*np.minimum(1,np.sqrt(np.clip(1-((14-np.minimum(th,14))/14)**2,0,1))*1.0+.10); r=.043+w*t; a=np.radians(th); X=sg*np.sin(a)*r*1.06; Z=.030+np.cos(a)*r*1.02; Y=.915-.34*w*t-.30*ss(.0,1,t)*w-.012*np.cos(a)*t-.008*(np.cos(a)>0)*np.cos(a); q=np.c_[X,Y,Z].astype(np.float32); dd=top.d(q); _,N=top.fit(q,0); q=q+N*np.maximum(.0035-dd,0)[:,None]; G.append(q)
        G=np.array(G); nn=unit(np.cross(np.gradient(G,axis=1),np.gradient(G,axis=0))); nn*=np.sign((nn*[0,1,0]+nn*(G-[0,.8,.03])).sum(-1,keepdims=True)); up=G+nn*.0045*(np.sin(np.linspace(.25,1,m)*np.pi)[:,None,None]**.5*.6+.4); full_=np.concatenate([G[::-1]-nn[::-1]*.0002,up],0); v,nv,f,st=grid_mesh(full_,False); ce=full_.reshape(-1,3).mean(0)
        if np.einsum('ij,ij->i',nv,np.repeat(np.concatenate([-nn[::-1],nn]),1,0).reshape(-1,3)).mean()<0: f=f[:,::-1].copy(); nv=-nv
        def cp(q): t=np.clip((q.st[:,0]-.5)*2,0,1); r=np.tile(hx('fbfbfe'),(len(t),1)); r=mixc(r,hx('7f9fee'),ss(.035,.02,np.abs(t-.80))*(q.st[:,0]>.5)); return r,.85
        s.add(part('collar',((v+[x0,0,0]).astype(np.float32),nv,f,st),cp,s.r.mix(lambda P:dict(Spine2=.7+0*P[:,0],Neck=.3+0*P[:,0])),dens=1.1,mat='plain',ao=.6))
    # 领口小花扣 + 扣子
    ball=lambda C,r,col,n_='btn',sq=.55,t=70:(lambda q:s.add(part(n_,((q[0]+[x0,0,0]).astype(np.float32),q[1],q[2]),plain(col,.35),W,dens=.7,mat='plain',ao=.5)))((lambda e:e.mesh(np.array(C)-r*1.4,np.array(C)+r*1.4,r/3.2,tri=t))(S().ell(C,(r,r,r*sq))))
    from cloth import drape
    for yy in(.825,.785,.745,.705,.665):
        for sg in(-1,1): Q_,_=drape(full,[(sg*(np.interp(yy,[.60,.70,.80,.93],[.046,.038,.030,.026])+.006),yy,.16)],.0012); ball(Q_[0],.0052,'f4f7ff')
    # 裙子：一整圈，24 道褶，里外两层
    N_=144; th=np.arange(N_)/N_*2*np.pi; R=[]; Y0,Y1=.668,.438; K=22
    for t in np.r_[np.linspace(0,1,16),1.012]:
        w=np.clip(t,0,1); rx=.092+.104*w**.80; rz=.076+.082*w**.80; a_=.055*ss(.05,.8,w); pl=1+a_*(np.cos(K*th)+.25*np.cos(2*K*th+1.)); R.append(np.c_[np.sin(th)*rx*pl,np.full(N_,Y0+(Y1-Y0)*t)+.006*w*np.cos(K*th),.055+np.cos(th)*rz*pl])
    IN=[]; 
    for t in(1.0,.8,.5,.2): w=t; rx=.092+.104*w**.80-.006; rz=.076+.082*w**.80-.006; pl=1+.055*ss(.05,.8,w)*np.cos(K*th); IN.append(np.c_[np.sin(th)*rx*pl,np.full(N_,Y0+(Y1-Y0)*t),.055+np.cos(th)*rz*pl])
    v,nv,f,st=grid_mesh(np.array(R+IN),True); mid=np.array([0,.55,.055]); 
    if np.einsum('ij,ij->i',nv[N_*8:N_*9],v[N_*8:N_*9]-mid).mean()<0: f=f[:,::-1].copy(); nv=-nv
    rows_=len(R)
    def skp(q):
        P=q.P-[x0,0,0]; a=np.arctan2(P[:,0]/1.24,P[:,2]-.055)/(2*np.pi); t=np.clip((Y0-P[:,1])/(Y0-Y1),0,1); inn=q.st[:,0]>(rows_-.5)/(rows_+3); r=ging(a*K*2*.0135,P[:,1],.0135); band=(t>.62)&(t<.86); u=(a*K/2)%1-.5; vv=(t-.735)*(Y0-Y1); sc=.030; ux=u*2*np.pi*.17/(K/2); vv=vv+np.where((np.floor(a*K/2)%2)==0,.010,-.010); ang=np.arctan2(vv,ux); rr=np.hypot(ux,vv); pet=.0165*(.62+.38*np.abs(np.cos(ang*2.5))); r=mixc(r,hx('fffdf4'),ss(.0006,-.0006,rr-pet)); r=mixc(r,hx('ffd257'),ss(.0006,-.0006,rr-.0052)); r=mixc(r,hx('5f86de'),ss(.012,.008,np.abs(t-.925))); r=mixc(r,hx('fbfcff'),ss(.968,.975,t)); r=r*(1+.10*(np.cos(a*2*np.pi*K)*ss(.05,.8,t)))[:,None]; return np.where(inn[:,None],hx('dfe8fb')*.9,np.clip(r,0,1)),.9
    def skw(P):
        X,Yy=P[:,0]-x0,P[:,1]; t=np.clip((Y0-Yy)/(Y0-Y1),0,1); fr=ss(-.09,.10,P[:,2]-.055); l=.86*t**.75*(.62+.38*fr); sx=ss(-.085,.085,X); return dict(Hips=1-l,LeftUpLeg=l*sx,RightUpLeg=l*(1-sx))
    s.add(part('skirt',((v+[x0,0,0]).astype(np.float32),nv,f,st),skp,s.r.mix(skw),dens=.85,ao=.7))
    bl=S(); bl.loft([(.50,0,.060,.098,.074,2.3),(.58,0,.058,.098,.078,2.3),(.645,0,.056,.090,.072,2.3)],cap=.02); bl.loft([(.462,.062,.062,.046,.050),(.50,.060,.062,.052,.056),(.56,.056,.060,.052,.060)],cap=.01,k=.015,m=1); add('bloom',bl,(-.13,.45,-.04),(.13,.66,.15),.006,420,plain('f4f6fd',.9),dens=.5)
    lg=S(); lg.loft([(.36,.066,.064,.036,.038),(.44,.065,.065,.041,.043),(.50,.064,.064,.045,.048)],cap=.004); q=lg.mesh((.0,.35,-.0),(.13,.51,.13),.005,tri=260); 
    # 口风琴背带：从右肩斜挎到左腰
    ps=[(-.052,.872,.035),(-.040,.855,.085),(-.015,.80,.133),(.030,.735,.145),(.075,.690,.140),(.108,.668,.140)]; bk=[(-.052,.872,.035),(-.045,.86,-.005),(-.01,.80,-.036),(.05,.72,-.036),(.098,.68,.01),(.118,.664,.09),(.118,.662,.135)]
    outer=S(); outer.o=list(full.o)
    for q_ in(ps,bk): Q_,N2=drape(outer,q_,.0045,22); s.add(part('strap',(lambda m:((m[0]+[x0,0,0]).astype(np.float32),*m[1:]))(sweep(Q_,np.array([[-1,-.5],[-1,.3],[-.8,.5],[.8,.5],[1,.3],[1,-.5]],float),.0085,.0045,N2)),plain('4a6fc4',.75),W,dens=.6))
    # 头发：帽子下面垂下来的大波浪
    H=Hair(s.f and type('h',(),dict(hw=.115,H=.29,chin=.925,cz=.045,rig=s.r,x0=x0,face0=None))(),seed=7); rn=np.random.default_rng(11)
    def tail(ang,top,bot,r0,r1,w,th_,amp,ph,layer,n=22):
        zt=.020-np.cos(np.radians(ang))*r0*.92; top=1.105+.62*zt; r0=r0*.90
        a=np.radians(ang); t=np.linspace(0,1,9); wv=np.sin(t*2*np.pi*1.35+ph)*amp*ss(.12,.6,t); rr=r0+(r1-r0)*ss(0,.55,t)-.018*ss(.72,1,t); ca_,sa=np.cos(a),np.sin(a); X=sa*rr*1.22+ca_*wv; Z=.020-ca_*rr*.92+sa*wv*.7+layer; Y=top+(bot-top)*t; L_=np.c_[X,Y,Z]; N=np.c_[np.sin(a)*np.ones(9),np.full(9,.10),-np.cos(a)*np.ones(9)]; m=H.lock(None,None,None,w,th_,n=n,P=L_,N=N,root=.80,tip=.62); return m
    for k,ang in enumerate(np.linspace(-112,112,11)): tail(ang,1.045-.02*abs(ang)/110,.655+.018*abs(ang)/110+rn.uniform(-.012,.012),.098,.128,.044,.020,.013,k*1.9,0.)
    for k,ang in enumerate(np.linspace(-98,98,10)): tail(ang,1.05,.625+rn.uniform(-.008,.020),.106,.150,.036,.019,.017,k*2.3+1,-.004)
    for k,ang in enumerate((-124,-108,108,124)): tail(ang,1.02,.735+rn.uniform(-.02,.02),.104,.128,.026,.015,.016,k*2.1,.004)
    for sg in(-1,1): # 胸前各一缕
        H.lock(None,None,None,.024,.014,n=20,P=[(sg*.108,1.03,.058),(sg*.116,.95,.066),(sg*.112,.885,.088),(sg*.096,.83,.112),(sg*.104,.775,.122),(sg*.090,.725,.128)],N=[(sg*.8,0,.5)]*20,root=.8,tip=.6)
    hw_=s.r.mix(lambda P:(lambda t:dict(Head=t,Spine2=1-t))(ss(.78,.99,P[:,1]))); hp=H.part('2c1b13',W=hw_,tipc='573524',dens=.62,rough=.60,groove=.8); hp['v']=hp['v']; s.add(hp); return s
ALL['beibei']=beibei
