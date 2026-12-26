"""12-26 按游戏实景定：涵涵、派派保留原来的衣服和头发，只换干净的脸、加眨眼、去掉塑料反光；北北保留原来的卷发，衣服用新做的。"""
from fixes import *; import fixes
from fixup import *
def hanhan3():
    s=Fix('hanhan'); c=s.col; m=(s.lab!=SKN)&(s.cen[:,1]>1.0)&(sat(c)<.12)&(luma(c)>.45)&~((np.abs(s.cen[:,0]-s.x0)<.09)&(s.cen[:,2]>-.02)&(s.cen[:,1]<1.15)); s.lab[m]=HAIR; s.eyekill(1.62,.024); s.kill((s.lab==SKN)&(s.cen[:,0]<-.1405)&(s.cen[:,1]>1.220)&(s.cen[:,1]<1.248)); s.kill((np.abs(s.cen[:,0]-.0915)<.007)&(s.cen[:,1]>1.250)&(s.cen[:,1]<1.283)&(s.cen[:,2]>.099)&(s.lab==HAIR)); s.crumbs(); s.snap(); s.matte(cloth=.88,hair=.66); s.smooth_skin(); return s
def paipai3():
    s=Fix('paipai'); x0=s.x0; P,c=s.cen,s.col; s.eyekill(1.5,.02); s.crumbs(); s.lab[(s.lab==HAIR)&(np.abs(P[:,0]-x0)>.128)&(P[:,1]>1.10)&(P[:,1]<1.30)&(luma(c)>.30)&(c[:,0]<c[:,1]*1.55)]=CLO; tan_=(P[:,1]>1.09)&(c[:,0]>c[:,1]*1.60); s.lab[tan_&(s.lab==CLO)]=HAIR; s.snap(); hr_=(P[:,1]>1.09)&(c[:,0]>c[:,1]*1.60)&(luma(c)<.42)
    s.refill(lambda P,N,c,L:(((np.abs(P[:,0]-x0)>.128)&(L==CLO))|((np.abs(P[:,0]-x0)>.150)&(P[:,1]>1.140)))&~hr_[s.o.texel(0)[3]]&(P[:,1]>1.10)&(P[:,1]<1.30)&(luma(c)<.56)&(c[:,0]>c[:,1]),lambda P,N,c,L:(P[:,1]>1.10)&(P[:,1]<1.30)&(L==CLO)&(luma(c)>.5),h=.02,flat=False); s.matte(cloth=.88); s.smooth_skin(); return s
def jiaxun3(): # 用户 12-26：发型、耳朵还是原来的好
    s=Fix('jiaxun'); x0=s.x0; s.cheeks(); s.crumbs(); s.snap(); s.smooth_skin()
    s.matte(cloth=.88,hair=.66); T_=s.o.texel(0)[3]; gh=np.median(s.col[(s.lab==CLO)&(s.col[:,1]>s.col[:,0]*1.12)&(s.cen[:,1]>.93)&(s.cen[:,1]<1.02)],0); s.paint(lambda P,N,c:(((s.lab[T_]!=SKN)&(P[:,1]>.935)&(P[:,1]<1.02)&(np.hypot(P[:,0]-x0,P[:,2])<.125)&(luma(c)<.20)&~(c[:,1]>c[:,0]*1.08)&(np.abs(P[:,0]-x0)>.040))*1.,np.tile(gh*.8,(len(c),1)))) if len(gh) else None; wh_=lambda c:(luma(c)>.62)&(sat(c)<.24); s.refill(lambda P,N,c,L:(P[:,2]>.0)&(np.abs(P[:,0]-x0)<.047)&(P[:,1]>.915)&(P[:,1]<.985)&((luma(c)<.36)&~((c[:,1]>c[:,0]*1.05)&(c[:,1]>c[:,2]*1.05))|((np.abs(P[:,0]-x0)<np.interp(P[:,1],[.915,.945,.975],[.043,.041,.030]))&~wh_(c))),lambda P,N,c,L:wh_(c)&(P[:,1]>.6)&(P[:,1]<.99)&(P[:,2]>0),h=.012); s.decal(bear('a5632f',clover=True),bearshape,x0-.002,.835,.031,lift=.0030); return s
def tangtuan3(): # 用户 12-26：弹袋不改色，眉毛、嘴、额头照原来的
    s=Fix('tangtuan'); o=s.o; x0=s.x0; P,c=s.cen,s.col; s.kill(o.prim>=2); s.lab[(luma(c)<.45)&(P[:,1]>1.15)&(P[:,1]<1.235)&(P[:,2]>.0)&(np.abs(P[:,0]-x0)<.128)&(s.rr>.05)&(c[:,0]>c[:,1])]=SKN
    grn=lambda c:(c[...,1]>c[...,0]*.90)&(luma(c)<.66); s.lab[(P[:,1]<1.19)&grn(c)&(P[:,1]>1.04)]=CLO; s.crumbs(); T_=o.texel(0)[3]; im0=o.im[0,'map'].reshape(-1,3)[o.texel(0)[0]].copy(); s.snap()
    s.paint(lambda P,N,c:(ss(1.335,1.345,P[:,1])*ss(1.425,1.415,P[:,1])*ss(.075,.065,np.abs(P[:,0]-x0-.02))*ss(.030,.020,np.abs(P[:,2]-s.f.at(P[:,0],P[:,1],s.f.Zs))),im0)) # 额头发根的弧线照原样
    s.matte(cloth=.88); s.smooth_skin(); dz_=P[:,2]-s.f.at(P[:,0],P[:,1],s.f.Zs); br=(np.abs(P[:,0]-x0)>.014)&(np.abs(P[:,0]-x0)<.0885)&(P[:,1]>1.308)&(P[:,1]<1.3415)&(dz_>-.003)&(dz_<.0125)&(s.lab!=CLO)&s.keep&~((isskin(c)|(s.lab==SKN))&(np.abs(P[:,0]-x0)>.074)); print('  眉',br.sum())
    s.paint(lambda P,N,c:(br[T_]*1.,np.tile(hx('3b231a'),(len(c),1))*(1+.25*(noise(P*[1,3,1],500)-.5))[:,None]),rough=.8)
    return s
def beibei3():
    s=beibei(own=True); hi=[i for i,k in enumerate(s.o.names) if 'Head' in k]; hw=(s.JW*np.isin(s.JI,hi)).sum(1)[s.o.F].min(1); P=s.cen # 发尾里混着旧书包的残渣，跟着身体走，跑起来会飘在背后
    s.kill((s.lab!=SKN)&(P[:,1]>.57)&(P[:,1]<.80)&(P[:,2]<-.03)&(hw<.5)); return s
def youyou3():
    s=Fix('youyou'); x0=s.x0; c=s.col; P=s.cen; r=s.rr; red=lambda c:(c[...,0]>.42)&(c[...,1]<c[...,0]*.42)&(c[...,2]<c[...,0]*.42)
    st=(P[:,1]>.848)&(P[:,1]<.905)&(r>.095)&~red(c)&(np.abs(P[:,0]-x0)>.09); tan=(~red(c))&(c[:,0]>c[:,1])&(c[:,1]>c[:,2])&(P[:,1]>.848)&(r>.082)&(c[:,0]<.74)&~isskin(c); s.lab[st|tan]=HAIR; s.crumbs(); s.snap(); s.matte(cloth=.88); s.smooth_skin(); R=lambda P,N,c,L:red(c)&(P[:,1]>.7)&(c[:,0]>.75)
    s.refill(lambda P,N,c,L:(P[:,2]>0)&((np.hypot(P[:,0]-x0,P[:,1]-.768)<.031)|(np.hypot(np.abs(P[:,0]-x0)-.054,(P[:,1]-.768))<.021)),R,h=.012); s.refill(lambda P,N,c,L:(P[:,2]<0)&(np.hypot(np.abs(P[:,0]-x0)-.031,P[:,1]-.806)<.021),R,h=.012)
    T_=s.o.texel(0)[3]; hm=np.array(s.hairm); s.paint(lambda P,N,c:(((s.lab[T_]==HAIR)&(P[:,1]>.95))*ss(.24,.36,luma(c))*.85,hm*(np.clip(luma(c)/luma(hm),.7,2.2)**.45)[:,None])) # 丸子头下面那圈辫子发灰
    s.decal(compass(),circle,x0-.001,.752,.0205,lift=.0030,keep=red(s.col)|((s.cen[:,1]>.735)&(np.hypot(s.cen[:,0]-x0,s.cen[:,1]-.768)<.026))); return s
def jiashuo3():
    s=Fix('jiashuo'); s.cheeks(); s.crumbs(); s.snap(); s.matte(cloth=.88); s.smooth_skin(); return s
def oudi3(): # 左肩那撮绿碎片是坏的：左半边衣服和帽兜照右半边镜像过来
    s=Fix('oudi'); x0=s.x0; P,c=s.cen,s.col; X=P[:,0]-x0; grn=lambda c:(c[...,1]>c[...,0]*1.15)&(c[...,1]>c[...,2]*1.3); s.eyekill(2.0,.03); s.cheeks()
    cl=(s.lab!=SKN)&(s.lab!=HAIR)
    s.kill((X>.045)&(P[:,1]>.80)&(P[:,1]<.99)&((c[:,1]>c[:,0]*1.12)|(c[:,2]>c[:,0]*1.05))&(P[:,1]>.868)) # 挂在耳朵下面的碎片
    up=(P[:,1]>.522)&(P[:,1]<.905)&cl&(np.abs(X)<.345)&~((c[:,0]>c[:,1]*1.25)&(P[:,1]<.56)&(P[:,2]>-.045)&(luma(c)<.5)); L0=np.interp(P[:,1],[.535,.60,.68,.76,.825],[.068,.056,.047,.042,.038])+.004; hd=((P[:,1]>.832)|((P[:,1]>.782)&(P[:,2]<-.03)&grn(c)&(s.fn[:,2]<.2)))&(s.rr<.140); L0=np.where(hd&(P[:,2]<.03),.0,L0); coat=up&((P[:,2]>-.045)|hd)
    r_,A_=s.comps(s.lab==HAIR); s.lab[(r_>=0)&(A_[np.maximum(r_,0)]<4e-4)&(P[:,1]<.905)]=CLO; hk=s.keep&(s.lab!=SKN)&(X>.05)&(P[:,1]>.84)&(P[:,1]<.965)&~(hd&(P[:,1]<.868)&grn(c)); r_,A_=s.comps(hk); s.kill((r_>=0)&(A_[np.maximum(r_,0)]<1.2e-3)&(P[:,1]<.95)); s.kill((P[:,1]>.862)&(c[:,2]>c[:,0]*.86)&(luma(c)<.70)&(s.lab!=SKN))
    s.crumbs(); s.snap(); s.matte(cloth=.88); s.refill(lambda P,N,c,L:(L!=HAIR)&(P[:,1]>.79)&(P[:,1]<.90)&(np.abs(P[:,0]-x0)<.12)&(P[:,2]<.05)&(s.rad(P)[0]>.05)&(L!=SKN)&~grn(c)&(luma(c)<.45)&(P[:,2]>-.10),lambda P,N,c,L:grn(c)&(P[:,1]>.78),h=.012,flat=False); s.paint(lambda P,N,c:(((np.abs(P[:,0]-x0)>np.interp(P[:,1],[.535,.60,.68,.76,.825],[.084,.072,.062,.056,.052]))&(P[:,1]>.56)&(P[:,1]<.83)&(P[:,2]>-.02)&(c[:,0]>.62)&(c[:,2]<c[:,0]*.45)&(c[:,1]>c[:,0]*.45)&(c[:,1]<c[:,0]*.98)&(s.lab[s.o.texel(0)[3]]==CLO))*1.,np.tile(np.median(s.col[grn(s.col)&(s.lab==CLO)],0),(len(c),1)))); s.mirror(coat&(X<-L0+.006)&s.keep,coat&(X>=L0)); s.crumbs(A=2.5e-4); s.smooth_skin(); return s
ALL.update(tangtuan=tangtuan3,hanhan=hanhan3,jiaxun=jiaxun3,paipai=paipai3,beibei=beibei3,youyou=youyou3,jiashuo=jiashuo3,oudi=oudi3)
