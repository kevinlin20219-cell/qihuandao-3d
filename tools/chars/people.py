"""八位伙伴。python3 people.py <id...|all> [--fast]"""
import sys, os, json, subprocess, time
from rig import *; from head import *; from cloth import *; import bake
OUT='/home/claude/chars_out'; BK='/home/claude/bk'
def leaf(sz=.017):
    t=np.linspace(0,1,12); w=np.sin(np.pi*t**.8)**.9*.42; return np.vstack([np.c_[w,t-.5],np.c_[-w[1:-1],t[1:-1]-.5][::-1]])*sz*2
def pin(b,g,x,y,z,sz=.016,W=None,rot_=28,front=True,col='8fc93a',P=None,N=None):
    "队徽：光之叶（八个人都有）"
    if P is None: Q,Nn=drape(g,[(x,y,z)],.002); P,N=Q[0],Nn[0]
    R=look(V(0,1,0),N)@rot('z',rot_); a=S(); a.ext(leaf(sz),.0028,.0018); a.cone((0,-sz*1.25,0),(0,-sz*.8,0),.0014,.0016,k=.002); v,n,f=a.mesh((-sz,-sz*1.5,-.006),(sz,sz*1.2,.006),.0013,tri=220); c0,c1=hx(col),hx('d9f07a')
    def pf(q): l=(R.T@(q.P-P).T).T; vein=np.minimum(np.abs(l[:,0]),np.abs(np.abs(l[:,0])*1.0-((l[:,1]*1.4)%(sz*.42)))+.0004*(np.abs(l[:,0])<.0006)); c=mixc(np.tile(c0,(len(l),1)),c1,ss(-sz,sz,l[:,1])*.7); return mixc(c,[.96,.98,.72],ss(.0009,.0003,np.abs(l[:,0]))*.9),.32
    b.add(part('pin',((R@v.T).T+P,(R@n.T).T,f),pf,W or b.r.body(),dens=1.6,mat='plain',ao=.5))
def camo(P,cols,s=1.):
    a,b_,c=(noise(P*[1,1.25,1]+o,17*s)+.45*noise(P+o,41*s)*.6 for o in(3.1,7.7,11.3)); r=np.tile(hx(cols[0]),(len(P),1)); e=lambda v,t:ss(t-.006,t+.006,v); r=mixc(r,hx(cols[1]),e(a,.70)); r=mixc(r,hx(cols[2]),e(b_,.76)); return mixc(r,hx(cols[3]),e(c,.83))
def tangtuan():
    r=Rig('tangtuan'); b=Body(r); K=['6f7b45','4f5c31','a39862','5d4632']; cp=lambda q,m=1.:(tone(q,camo(q.P,K),.04)*m,.82)
    h=Head(r,chin=1.140,top=1.425,hw=.130,ew=.86,eu=.76,el=.64,re=.31,ear=1.12,brow=(.0090,'33211a',.04,.02,1.12),lash=0,mw=.40,mc=.055,jaw=1.05,iris='6a4023',neck=.052)
    H=Hair(h,tilt=26,grow=.010,seed=4); e=ends([(0,82),(30,84),(60,92),(80,98),(100,100),(120,108),(150,118),(180,120)]); H.dome(e,h=.006); R=H.r
    for l,(a0,a1,n,w,lf,am) in enumerate(((.50,1.08,20,.027,.010,50),(.26,.90,17,.028,.016,40),(.05,.66,12,.028,.024,30))):
        for i in range(n):
            p=(i+.5*(l%2)+R.uniform(-.2,.2))*360/n; E=e(p); q=R.choice([-1,1])*R.uniform(.5,1); k=.003+l*.009
            if min(p,360-p)<am: continue
            a=np.array([a0,a0+(a1-a0)*.35,a0+(a1-a0)*.72,a1])*E+R.uniform(-4,4); H.lock(a,[p,p+q*2,p+q*9,p+q*26],[k,k+.013,k+.013+lf*.4,k+.008+lf*R.uniform(1.,1.9)],w*R.uniform(.75,1.15),.018*R.uniform(.9,1.2),n=13,tip=.8,root=.45)
    for P,w in (([(-6,82,.016),(-10,52,.036),(-20,28,.032),(-34,12,.022)],.026),([(10,80,.016),(14,52,.040),(6,26,.036),(-10,11,.024)],.026),([(30,76,.014),(34,48,.034),(38,24,.028),(28,8,.018)],.025),([(60,72,.012),(56,44,.026),(62,22,.022),(74,6,.018)],.025),([(-50,74,.012),(-46,46,.028),(-54,24,.024),(-68,8,.018)],.025),([(78,66,.012),(74,40,.022),(80,20,.020),(92,2,.014)],.024),([(-78,66,.012),(-72,40,.022),(-80,20,.020),(-94,2,.014)],.024),([(-20,86,.026),(-24,62,.052),(-44,44,.050),(-64,40,.050)],.023),([(24,86,.028),(20,62,.056),(38,46,.056),(60,46,.056)],.023),([(0,88,.030),(-2,66,.060),(8,50,.062),(22,44,.066)],.020)): H.face(P,w,.017,root=.5,tip=.8)
    # 上衣
    z=.030; g=b.top([(.735,.150,.112,.044),(.80,.158,.120,.044),(.90,.160,.122,.040),(1.0,.158,.110,.030),(1.07,.130,.088,.016),(1.115,.082,.066,.006),(1.135,.066,.060,.004)],[(.09,.074,.078),(.17,.070,.074),(.26,.064,.066),(.355,.063,.064)],k=.05)
    b.sleeve_folds(g,.17,.33,.0045,5,3,.062); b.body_folds(g,[[(.16,.83,.02),(.10,.80,.15),(.02,.81,.17)],[(.12,1.02,.09),(.15,.96,.08),(.16,.92,.05)]],.0035)
    a=g.mesh((-.38,.715,-.13),(.38,1.15,.2),.0045,tri=2600); b.add(part('shirt',a,cp,r.body(),dens=.8,bump=lambda q:weave(q.P)))
    # 挽起来的袖口
    c=S(); Rx=look((1,0,0),(0,0,1)); yz=(b.sh[1],b.sh[2]); 
    for x,rr in((.343,.0665),(.362,.068),(.381,.0665)): c.loft([(x-.0115,-yz[0]*1,yz[1],rr*.985,rr,2.1),(x,-yz[0],yz[1],rr+.003,rr+.004,2.1),(x+.0115,-yz[0],yz[1],rr*.985,rr,2.1)],cap=.006,k=.004,R=Rx)
    sgn=np.sign(Rx[1,0]); 
    for o in c.o: pass
    c=S()
    for x,rr in((.345,.066),(.366,.0675),(.386,.066)): c.loft([(x-.012,sgn*yz[0],yz[1],rr*.98,rr*.98,2.1),(x,sgn*yz[0],yz[1],rr+.003,rr+.004,2.1),(x+.012,sgn*yz[0],yz[1],rr*.98,rr*.98,2.1)],cap=.006,k=.004,R=Rx)
    c.loft([(.385,sgn*yz[0],yz[1],.055,.055,2.),(.42,sgn*yz[0],yz[1],.055,.055,2.)],cap=.003,R=Rx,comb=1,k=.004); a=c.mesh((.32,yz[0]-.09,yz[1]-.09),(.41,yz[0]+.09,yz[1]+.09),.003,tri=620); b.add(part('cuff',a,lambda q:(tone(q,camo(q.P,K)*.55+hx('a9a274')*.55,.04),.85),r.body(),dens=.7),mir=True)
    # 立领
    c=S(); t=np.linspace(-2.75,2.75,15); c.tube([(np.sin(u)*.074,1.118+.016*np.cos(u/1.15+np.pi)*1.+.010,.008+np.cos(np.pi-u)*.066*1.05-.0,.0135) for u in t]); c=S(); c.loft([(1.095,0,.006,.086,.076,2.),(1.125,0,.002,.079,.071,2.),(1.158,0,-.004,.086,.079,2.)],cap=.008); c.loft([(1.08,0,.006,.074,.064,2.),(1.125,0,.002,.066,.058,2.),(1.18,0,-.004,.076,.070,2.)],cap=.002,comb=1,k=.005); c.ext([(-.052,1.175),(0,1.088),(.052,1.175)],.09,.004,k=.006,comb=1,c=(0,0,.10)); a=c.mesh((-.11,1.08,-.10),(.11,1.17,.11),.003,tri=700); b.add(part('collar',a,cp,r.mix(lambda P:dict(Spine2=.6+0*P[:,0],Neck=.4+0*P[:,0])),dens=.8))
    # 战术背心
    v=S(); v.o=list(g.o); v.off(.011); v.box((0,.915,.04),(.150,.118,.2),.03,k=.012,comb=2); v.cyl((.196,1.035,.02),.080,.2,.01,R=rot('x',90),k=.02,comb=1,m=1); vb=S(); vb.o=list(v.o); vm=['7c7a48','5f5f36','918d58']
    sh=Sheet(-.16,.16,.79,1.05)
    for y in(.985,.965,.945): sh.line([(-.12,y),(.12,y)],vm[1],.0135,h=.7); [sh.line([(x,y-.006),(x,y+.006)],vm[0],.0022,.9,h=-.5) for x in np.linspace(-.10,.10,9)]
    sh.seam([(-.128,1.02),(-.128,.82),(.128,.82),(.128,1.02)]); 
    a=v.mesh((-.17,.78,-.12),(.17,1.05,.2),.004,tri=1500); b.add(part('vest',a,lambda q:(sh.on(q.P,tone(q,hx(vm[0])),q.N[:,2]>.2),.8),r.body(),dens=.9,bump=lambda q:sh.z(q.P,q.N[:,2]>.2)*.0016+weave(q.P)))
    for x in(-.082,0,.082):
        Q,N=drape(vb,[(x,.868,.18)],.012); P,Nn=Q[0],unit(N[0]*[1,.2,1]); Rr=look((0,1,0),Nn); p=S(); p.box((0,0,0),(.034,.040,.0165),.009).ell((0,-.008,.006),(.031,.030,.017),k=.01); p.push(); p.box((0,.022,.004),(.0365,.0215,.0185),.008); p.pop(k=.0012); p.box((0,.002,.0235),(.0085,.013,.0045),.002,k=.001); m=p.mesh((-.045,-.05,-.03),(.045,.055,.04),.0026,tri=420)
        def pp(q,P=P,Rr=Rr): l=(Rr.T@(q.P-P).T).T; c=tone(q,hx(vm[2])); c=mixc(c,hx(vm[1]),ss(.0010,.0,np.abs(l[:,1]-.0005))*.7); c=mixc(c,hx('3b3b34'),(np.abs(l[:,0])<.0092)*(l[:,2]>.0225)*1.); fl=np.maximum(np.abs(l[:,0])/.031,np.abs(l[:,1]-.0225)/.0165); return mixc(c,[1,1,.9],.32*ss(.07,.02,np.abs(fl-1))*(np.sin((l[:,0]+l[:,1])*1500)>-.2)*(l[:,2]>.012)),.78
        b.add(part('pouch',((Rr@m[0].T).T+P,(Rr@m[1].T).T,m[2]),pp,r.body(),dens=.95))
    # 腰带
    c=S(); c.loft([(.748,0,.044,.160,.122,2.35),(.784,0,.044,.163,.125,2.35)],cap=.005); a=c.mesh((-.18,.74,-.1),(.18,.79,.19),.0035,tri=420); b.add(part('belt',a,plain('57532f',.75),r.body(),dens=.6)); b.add(buckle(V(0,.766,.1705),V(0,0,1),V(0,1,0),.050,.040,'35352f',r.body(),d=.012,rough=.45))
    # 裤子
    kx,hx_=b.kn[0],b.hp[0]; g2=b.pants([(.600,.122,.100,.050),(.68,.146,.114,.050),(.76,.146,.110,.046)],[(.70,.072,.054,.076,.100),(.58,.092,.060,.074,.084),(.44,.126,.066,.066,.072),(.36,.140,.058,.068,.074),(.25,.155,.045,.070,.076),(.195,.164,.040,.060,.064)],k=.02)
    b.body_folds(g2,[[(kx-.05,.33,.10),(kx+.01,.31,.13),(kx+.07,.33,.09)],[(.10,.285,.09),(.16,.262,.12),(.22,.285,.07)],[(.21,.24,.08),(.17,.225,.12),(.11,.242,.09)],[(.04,.67,.14),(.09,.64,.15),(.14,.655,.10)],[(.10,.27,-.03),(.16,.25,-.04),(.21,.275,-.01)],[(.02,.60,.13),(.05,.585,.14),(.09,.60,.14)]],.0045); a=g2.mesh((-.26,.175,-.09),(.26,.775,.18),.0045,tri=3000); b.add(part('pants',a,cp,r.body(),dens=.75,bump=lambda q:weave(q.P)))
    # 侧袋、护膝
    p=S(); p.push(); [p.o.append(o) for o in g2.o]; p.off(.013); p.box((.185,.545,.062),(.045,.062,.050),.014,R=rot('z',9),comb=2,k=.006); p.pop(); f_=S(); f_.push(); [f_.o.append(o) for o in g2.o]; f_.off(.018); f_.box((.185,.594,.062),(.05,.021,.054),.008,R=rot('z',9),comb=2,k=.004); f_.pop(); p.o+= [*f_.o]; a=p.mesh((.10,.46,-.01),(.24,.64,.14),.0032,tri=520); b.add(part('cargo',a,lambda q:cp(q,1.06),r.body(),dens=.8),mir=True)
    k_=S(); k_.push(); [k_.o.append(o) for o in g2.o]; k_.off(.014); k_.box((kx+.004,.415,.14),(.052,.060,.075),.022,comb=2,k=.010); k_.pop(); k_.push(); [k_.o.append(o) for o in g2.o]; k_.off(.021); k_.box((kx+.004,.415,.14),(.036,.042,.075),.016,comb=2,k=.008); k_.pop(k=.004); a=k_.mesh((.05,.34,.06),(.21,.49,.17),.003,tri=560)
    b.add(part('kneepad',a,lambda q:(mixc(tone(q,hx('6d6b3e')),hx('8d8a5a'),ss(1.02,.98,np.maximum(np.abs(q.P[:,0]-kx-.004)/.034,np.abs(q.P[:,1]-.415)/.040))),.6),r.body(),dens=.75),mir=True)
    for y in(.447,.383):
        c=S(); w=np.interp(y,[.36,.44],[.140,.126]); c.push(); [c.o.append(o) for o in g2.o]; c.off(.004); c.box((w,y,.05),(.12,.0095,.12),.003,comb=2,k=.002); c.pop(); a=c.mesh((.03,y-.02,-.05),(.24,y+.02,.17),.0036,tri=240); b.add(part('kband',a,plain('4a4a35',.8),r.body(),dens=.4),mir=True)
    # 手套
    def glove(b_,sd,g_,m1,hh,q0):
        sg=1 if sd=='Left' else -1; J=r.j; q=S(); q.push(); [q.o.append(o) for o in g_.o]; q.off(.0036); x0,x1=hh[0]-sg*.030,np.mean([m[0] for m in m1])+sg*.020; q.box(((x0+x1)/2,hh[1],hh[2]),(abs(x1-x0)/2,.12,.12),.003,comb=2,k=.003); q.pop(); q.push(); [q.o.append(o) for o in g_.o]; q.off(.0075); q.box((hh[0]-sg*.016,hh[1],hh[2]),(.0135,.1,.1),.005,comb=2,k=.004); q.pop(k=.002); kn=[]
        for m in m1: q.ell(m+V(-sg*.004,.0135,0),(.0115,.0075,.0095),k=.004); kn.append(m)
        lo,hi=np.minimum(x0,x1)-.01,np.maximum(x0,x1)+.01; a=q.mesh((lo,hh[1]-.10,hh[2]-.09),(hi,hh[1]+.06,hh[2]+.09),.0026,tri=950); mx=np.array(m1)
        def pf(z): d=np.min([np.linalg.norm((z.P-m-V(-sg*.004,.012,0))*[1,1,1.],axis=1) for m in m1],0); c=tone(z,hx('6a683c')); c=mixc(c,hx('2f2f2b'),ss(.0135,.0125,d)); c=mixc(c,hx('2f2f2b'),ss(.0,.003,(z.P[:,0]-(mx[:,0].mean()+sg*.008))*sg)); return mixc(c,hx('4a4a35'),(np.abs(z.P[:,0]-hh[0]+sg*.016)<.0145)*1.),.62
        b.P.append(part('glove',a,pf,r.hand(sd),dens=.85))
    b.hands(fat=1.22,glove=glove)
    b.shoe(w=.056,hs=.034,col='5f6138',c2='34342e',sole='3a3833',tread='26251f',cap='34342e',tongue='5f6138',lace='c9b98a',high=.170,puff=1.12,boot=True,ph=1.12,tri=2900)
    # 背包：大包 + 卷起来的垫子 + 绳圈
    c,hh=V(0,.925,-.155),(.118,.142,.058); bg,L_,Rb=b.bag(c,hh,'6b6b3c','585a33',trim='46452b',buck='35352f'); 
    m=S(); m.cyl(L_((0,.180,.012)),.043,.150,.012,R=Rb@rot('z',90)); 
    def roll(q): l=(Rb.T@(q.P-L_((0,.180,.012))).T).T; rr=np.hypot(l[:,1],l[:,2]); a_=np.arctan2(l[:,1],l[:,2]); c_=tone(q,hx('c08a4e')); return mixc(c_,hx('7d5230'),ss(.146,.149,np.abs(l[:,0]))*(np.sin(rr*1150+a_)>0)*.8),.85
    b.add(part('roll',m.mesh((-.17,1.0,-.24),(.17,1.18,-.05),.004,tri=420),roll,r.rigid('Spine2'),dens=.5))
    for x in(-.082,.082): t=np.linspace(0,2*np.pi,15); Q=np.array([L_((x,.180+np.cos(u)*.0455,.012+np.sin(u)*.0455)) for u in t]); b.add(part('rband',sweep(Q,STRAP,.0085,.005,np.array([Rb@V(0,np.cos(u),np.sin(u)) for u in t]),cap=(0,0)),plain('46452b',.7),r.rigid('Spine2'),dens=.4))
    for k in range(3): t=np.linspace(0,2*np.pi,21); Q=np.array([L_((.150+.011*k,-.055+np.cos(u)*.050,.004+np.sin(u)*.040)) for u in t]); b.add(part('rope',sweep(Q,ring(6),.0065,.0065,np.array([(1,0,0)]*21),cap=(0,0)),lambda q:(tone(q,hx('d8b77c'))*(1-.22*(np.sin(q.st[:,0]*150+q.st[:,1]*6.28)>.3))[:,None],.85),r.rigid('Spine2'),dens=.4))
    vv=S(); vv.o=list(vb.o); vv.off(.002); vv.push(); [vv.o.append(o) for o in g.o]; vv.pop(); b.straps(vv,c,hh,'585a33',w=.032,edge='46452b',xt=.098,front=.14,buck=('35352f',(13,18)))
    pin(b,vb,-.106,1.012,.16,.017)
    return b,h.parts()+[H.part('3a261c',tipc='6b4630')]+b.P
ALL=dict(tangtuan=tangtuan)
def make(k,fast=False):
    t=time.time(); b,P=ALL[k](); o=f'{BK}/{k}'; print(k,'造型',round(time.time()-t,1),'s'); by={}
    for p in P: by[p['name']]=by.get(p['name'],0)+len(p['f'])
    print('  ',by); bake.build(k,P,o,tex=1024 if fast else 2048,rays=14 if fast else 56); json.dump(b.r.names,open(o+'/joints.json','w')); subprocess.check_call(['node','assemble.mjs',k,o,f'{OUT}/{k}.glb'])
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x[0]!='-']
    for k in(list(ALL) if a==['all'] else a): make(k,'--fast' in sys.argv)
