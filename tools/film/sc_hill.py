"""05 还差一个人（23.3–28 秒）+ 06 奇幻岛（28–32 秒）。+Y 是山顶方向"""
from run import *; from skyparts import *
F0,F1=558,769; clear(); s,cam=setup(spp=8,bounces=4,ao_dist=12); s.render.fps=24; rg=np.random.default_rng(31); SH=os.environ.get('SHOT',''); E_SHOT=SH=='E'; NW_=SH in('B','C','D'); D_SHOT=SH=='D'; SUN=np.array((.40,.86,.33) if E_SHOT else (-.58,.66,.40)); SUN/=np.linalg.norm(SUN); skyenv(FW+('/hill_skyE3.hdr' if E_SHOT else '/hill_skyD.hdr' if D_SHOT else '/hill_sky.hdr'),SUN,(1.0,.66,.42) if E_SHOT else (1.0,.66,.42),(.06,.19,.55),(3.4,1.75,.62) if E_SHOT else (2.4,1.15,.38),.5,mode=1,z0=560.,z1=1000.,scale=950. if not E_SHOT else 1250.,cover=.22 if E_SHOT else .33 if D_SHOT else .50,dens=.022,ds=130.,da=.48,suncol=(4.6,3.1,1.8),top=(.27,.36,.56),bot=(.20,.23,.32),far=16000.,steps=110); sunlamp(SUN,12.5 if E_SHOT else 12. if D_SHOT else 10.5 if NW_ else 9.,.012,(1,.78,.50) if E_SHOT or D_SHOT else (1,.80,.56)); sunlamp((-.25,-.85,.50) if E_SHOT else (.45,-.8,.55),2.0 if E_SHOT else 1.5,.35,(.92,.93,1.))
rv=lambda y:150*np.sin(y*.0055+.6)+70*np.sin(y*.013)-60
def G(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); up=np.where(y<0,-.13*np.abs(y)**1.02,.012*y)+.16*(fbm(x*.22,y*.22,4)-.5)*2+1.2*(fbm(x*.03,y*.03,3)-.5); e=ss(25,210,y+26*(fbm(x*.02,3+y*0,3)-.5)*2+np.abs(x)*.25); e=np.maximum(e,ss(60,260,np.abs(x))*.96)
    pl=-86+20*(fbm(x*.005,y*.005,5)-.45)+7*(fbm(x*.02,y*.02,4)-.5); m=ss(900,2100,y+260*(fbm(x*.002,1.3+y*0,3)-.5)*2-np.abs(x)*.05); m=m*(1-.93*np.exp(-((x-rv(np.minimum(y,2100))*(1-.6*ss(1500,2600,y)))/(270+150*ss(1500,3000,y)))**2)); pl=pl+m*540*ridged(x*.0011+5.2,y*.0011+2.4,7,.44)**1.1+70*ss(500,1300,y)*fbm(x*.004,y*.004,4)*ss(120,420,np.abs(x-rv(y)))
    wd=15+26*ss(1500,300,y); d=np.abs(x-rv(y)); pl=pl*(1-0)+0; pl=np.where(d<wd*2.6,np.minimum(pl,-93+7.5*ss(wd*.75,wd*2.6,d)+np.maximum(pl+88,0)*ss(wd*1.2,wd*2.6,d)),pl); lk=np.hypot((x-390),(y-560)*1.25)/150; pl=np.where(lk<1.7,-95+(np.maximum(pl,-84)+95)*ss(.9,1.7,lk),pl)
    sea=ss(1500,2300,np.hypot(x*1.0,(y-700)*.62)+240*(fbm(x*.0022,y*.0022,4)-.5)*2); pl=pl-60*sea*(1-m*.9); return up*(1-e)+pl*e
soil=pbr('坡土','soil',.5,.6,.03,.85,tint=(1.6,2.5,.60) if D_SHOT else (1.0,1.15,.55))
g=grid(dense(-70,70,.16,2.2,0,16),np.concatenate([np.arange(-60,34,.16),np.arange(34,120,.9)]),G,soil,'坡')
m,t=mat('岛地'); geo=t.n('ShaderNodeNewGeometry'); px=t.n('ShaderNodeSeparateXYZ',{0:geo.outputs['Position']}); nr=t.n('ShaderNodeSeparateXYZ',{0:geo.outputs['Normal']}).outputs[2]; n1=t.n('ShaderNodeTexNoise',{0:geo.outputs['Position'],2:.012,3:8.,4:.62}).outputs[0]; n2=t.n('ShaderNodeTexNoise',{0:geo.outputs['Position'],2:.030,3:5.}).outputs[0]
gc=t.mix(n1,(.045,.085,.018),(.16,.19,.045)); rc_,rh=tex(t,'rock',.008,geo.outputs['Position']); c=t.mix(t.rng(nr,.80,.62),gc,t.mix(.28,t.mix(n1,(.17,.155,.14),(.36,.325,.29)),t.mix(1.,rc_,(1.2,1.12,1.05),'MULTIPLY'))); sn=t.math('MULTIPLY',t.rng(t.math('ADD',px.outputs[2],t.math('MULTIPLY',n1,160.)),150.,230.),t.rng(t.math('ADD',nr,t.math('MULTIPLY',n2,.3)),.66,.80)); c=t.mix(sn,c,(.84,.88,.95)); c=t.mix(t.rng(px.outputs[2],-89.0,-91.),c,(.42,.36,.25)); t.set(t.b,'Base Color',c); t.set(t.b,'Roughness',.9); t.set(t.b,'Specular IOR Level',.2); n3=t.n('ShaderNodeTexNoise',{0:geo.outputs['Position'],2:.016,3:3.5,4:.58}).outputs[0]; t.set(t.b,'Normal',t.n('ShaderNodeBump',{'Strength':.55,'Distance':16.,'Height':n3}))
grid(np.concatenate([np.arange(-3600,-700,24.),np.arange(-700,700,5.),np.arange(700,3600,24.)]),np.concatenate([np.arange(118,900,4.),np.arange(900,3400,8.)]),G,m,'岛')
W=water('岛水',(.008,.05,.06),.07,.25,.006,.03,flow=(0,0),dist=1.2); mesh('海',[(-60000,-3000,-89.2),(60000,-3000,-89.2),(60000,90000,-89.2),(-60000,90000,-89.2)],[(0,1,2,3)],W)
grid(np.concatenate([np.arange(-1500,-120,30.),np.arange(-120,120,3.),np.arange(120,1530,30.)]),np.concatenate([np.arange(-1700,-200,20.),np.arange(-200,-57,2.5)]),lambda x,y:G(x,y)+ss(-260,-900,y)*110*ridged(x*.0022,y*.0022+4,5)-.05,m,'后山')
# 远处的林子、樱花、雪松
lf=leafmat('林',(.028,.070,.012),(.10,.15,.028),.4,.95,.04,var=.07); pk=leafmat('樱',(.80,.42,.52),(.95,.72,.78),.5,.9,.05,(1.1,.95,1.),.05); dk=leafmat('松',(.014,.040,.018),(.035,.07,.03),.25,.95,.04)
FT=[clump(k,lf,320,5.,1.15) for k in range(3)]+[clump(9,pk,420,4.4,.85),clump(8,pk,420,4.4,.85)]
def spike(seed): g_=np.random.default_rng(seed); n=330; h=g_.random(n)**.8; a=g_.random(n)*6.28; r=2.6*(1-h)**.9*(.35+.65*g_.random(n)); P=np.stack([np.cos(a)*r,np.sin(a)*r,h*12],1); mb=MB(); blades(mb,P,np.stack([np.cos(a),np.sin(a),-.35*np.ones(n)],1),np.tile((0,0,1.),(n,1)),1.5*(1.15-h),.55,g_,0); o=mb.obj('松',dk); proto([o]); return o
FT+=[spike(1),spike(2)]
def put(n,x0,x1,y0,y1): x=rg.uniform(x0,x1,n); y=y0+(y1-y0)*rg.random(n)**1.35; z=G(x,y); return x,y,z
x,y,z=put(150000,-1500,1500,150,2300); q=1.5; sl=np.hypot(G(x+q,y)-z,G(x,y+q)-z)/q; den=fbm(x*.006+9,y*.006,4); hp=y<230; ok=(z>-84.5)&(sl<.85)&(z<215)&((den>.33)|(z>-20))&(np.hypot(x,y-60)>105); x,y,z,den=x[ok],y[ok],z[ok],den[ok]; xb,yb=rg.uniform(-900,900,16000),-165-800*rg.random(16000)**1.3; zb=G(xb,yb)+ss(-260,-900,yb)*110*ridged(xb*.0022,yb*.0022+4,5); kb=(fbm(xb*.008+3,yb*.008,3)>.42); x,y,z=np.concatenate([x,xb[kb]]),np.concatenate([y,yb[kb]]),np.concatenate([z,zb[kb]]); n=len(x); ch=(np.hypot((x+250)/1.5,(y-430)*.8)<120+60*(fbm(x*.02,y*.02,3)-.5)*2)|(np.hypot((x-150),(y-800)*.55)<74+95*(fbm(x*.024+5,y*.024,4)-.5)*2); hi=(z+60*rg.random(n)>40)&(y>0); I=np.where(hi,5+rg.integers(0,2,n),np.where(ch,3+rg.integers(0,2,n),rg.integers(0,3,n))); print('远树',n); 
pi=np.where((I==3)|(I==4))[0]; cell=np.stack([np.floor((x[pi]+.35*y[pi])/12.5),np.floor(y[pi]/12.5)],1); _,u_=np.unique(cell,axis=0,return_index=True); tp=pi[u_]; tp=tp[rg.random(len(tp))<.80]; nt_=len(tp); print('远处樱花树',nt_); sz=rg.uniform(.6,1.5,nt_); of=np.array([(0,0,8.6),(2.9,.6,6.6),(-2.6,1.4,6.9),(.5,-3.0,6.3),(-.9,2.7,7.2),(1.9,-1.9,4.9),(-2.4,-1.8,4.8)]); PX=(np.stack([x[tp],y[tp],z[tp]],1)[:,None]+of[None]*sz[:,None,None]+rg.normal(0,.6,(nt_,7,3))).reshape(-1,3); PS=np.repeat(sz,7)*rg.uniform(.46,.72,nt_*7); PI=3+rg.integers(0,2,nt_*7); kp=~((I==3)|(I==4)); x,y,z,hi,I=x[kp],y[kp],z[kp],hi[kp],I[kp]; n=len(x)
fs=scatter('樱',FT[3:5],PX,np.stack([rg.normal(0,.3,len(PX)),rg.normal(0,.3,len(PX)),rg.random(len(PX))*6.28],1),PS*1.05,PI-3)
mb=MB(); near_=np.argsort(y[:0]) if 0 else None
for j in np.where(PX.reshape(nt_,7,3)[:,0,1]<900)[0]: p=np.array((x_:=PX[j*7,0],PX[j*7,1],0.)); p[2]=float(G(np.float64(p[0]),np.float64(p[1]))); tube(mb,np.array([p-(0,0,.5),p+np.array((0,0,6.*sz[j]))]),np.array([.55,.3])*sz[j],5)
if len(mb.V if hasattr(mb,'V') else [1]): mb.obj('樱干',[dk])
fs+=scatter('林',FT,np.stack([x,y,z+np.where(hi,-.5,3.2)],1),np.stack([np.zeros(n),np.zeros(n),rg.random(n)*6.28],1),rg.uniform(.7,1.5,n),I)
# 灯塔、玻璃温室（远处的小点）
wl=pbr('白墙','rock',.2,.3,.05,.7,tint=(1.9,1.85,1.75)); rd,rt=mat('红'); rt.set(rt.b,'Base Color',(.42,.05,.03)); lx,ly=300,470; mb=MB(); tube(mb,np.array([(lx,ly,z_) for z_ in np.linspace(-92,-52,8)]),np.linspace(6.5,4.2,8),20); tube(mb,np.array([(lx,ly,z_) for z_ in(-52,-51,-47,-46.9,-43,-41)]),np.array([5.4,5.4,3.6,4.4,2.2,.1]),20,mi=1); mb.obj('灯塔',[wl,rd])
r=rock(3,m,5,.4,.45,link=True); r.scale=(26,22,18); r.location=(lx,ly,-92)
gl,gt=mat('玻璃'); gt.set(gt.b,'Base Color',(.55,.75,.72)); gt.set(gt.b,'Roughness',.08); gt.set(gt.b,'Metallic',.25); mb=MB(); zz=float(G(-120,330)); a=np.linspace(0,1,9)*math.pi/2; tube(mb,np.array([(-120,330,zz+q_) for q_ in(0,9,*(9+17*np.sin(a)))]),np.array([17,17,*(17*np.cos(a)+.2)]),16); mb.obj('温室',[gl])
[fog(q_,(.80,.66,.52) if E_SHOT else (.56,.60,.68),1/7000. if E_SHOT else 1/8500.) for q_ in(m,W,lf,pk,dk,wl,rd,gl)]
# 握手镜头身后：三层雾里的远山，盖住地平线那条米色
if D_SHOT:
    for i_,(d_,h_,c_,e_) in enumerate(((2600,250,(.66,.71,.79),.95),(1900,150,(.57,.64,.70),.88),(1300,72,(.46,.54,.56),.76))):
        a_=np.radians(np.linspace(-25,62,420)); X_=np.cos(a_)*d_; Y_=np.sin(a_)*d_; top=-20+h_*(.35+.95*ridged(a_*4.2+i_*3.7,a_*0+i_,5))+h_*.08*fbm(a_*60,a_*0+i_,4); V_=np.concatenate([np.stack([X_,Y_,np.full(420,-160.)],1),np.stack([X_,Y_,top],1)]); o_=mesh('远山雾',V_,np.stack([np.arange(419),np.arange(1,420),np.arange(421,840),np.arange(420,839)],1),emis('远山雾',c_,e_)); o_.visible_diffuse=o_.visible_shadow=o_.visible_glossy=False
# 近处草坡
gr=leafmat('草',(.035,.085,.012),(.14,.19,.035),.42,.5,.3); dry=leafmat('干草',(.22,.19,.07),(.36,.30,.12),.35,.6,.2); st=leafmat('茎',(.05,.11,.02),(.10,.17,.03),.3); wh=leafmat('白瓣',(.80,.80,.76),(.92,.90,.86),.35,.5,.2,(1,1,1),.0); ye,yt=mat('蕊'); yt.set(yt.b,'Base Color',(.80,.45,.03)); yl=leafmat('黄瓣',(.85,.55,.03),(.95,.70,.08),.4,.5,.2,(1,1,.8),.0); bl=leafmat('蓝瓣',(.12,.20,.62),(.25,.36,.80),.4,.5,.2,(1,1,1.1),.0); rdp=leafmat('红瓣',(.62,.05,.02),(.80,.12,.04),.45,.5,.2,(1.2,.8,.7),.0)
gg=[grass(k,gr,34,.20,.09,.0052) for k in range(4)]+[grass(7,dry,14,.27,.09,.0036)]; fl=[daisy(k,[st,wh,ye],.24,.024,13) for k in range(3)]+[daisy(5,[st,yl,ye],.20,.017,6,n=4),daisy(6,[st,bl,ye],.17,.011,5,n=6),daisy(7,[st,rdp,ye],.27,.034,5,n=2)]
def strew(n,x0,x1,y0,y1,pw=1.): x=rg.uniform(-1,1,n); x=np.sign(x)*np.abs(x)**pw*x1; y=rg.uniform(y0,y1,n); return np.stack([x,y,G(x,y)],1)
P=np.concatenate([strew(52000,-1,11,-21,32,1.25),strew(26000,-1,34,-44,40,1.)]); FT_=os.environ.get('FEET')=='1'; low=(np.abs(P[:,0]-(2.2 if FT_ else 2.35))<(1.45 if FT_ else .5))&(P[:,1]>-13.6)&(P[:,1]<-8.6); keep=np.ones(len(P),bool) if FT_ else ~low; lowk=low[keep]; P=P[keep]; n=len(P); lane=(np.abs(P[:,0]-.12)<.95)&(P[:,1]>-13.5)&(P[:,1]<-5.6) if SH=='C' else np.zeros(n,bool); near=[scatter('草',gg,P,np.stack([rg.normal(-.05,.13,n),rg.normal(0,.13,n),rg.random(n)*6.28],1),rg.uniform(.65,1.35,n)*np.where(np.arange(n)<51000,1,1.35)*np.where(lowk&FT_,.52,1)*np.where(lane,.40,1),rg.choice(5,n,p=[.235,.235,.235,.235,.06]))]
if D_SHOT: # 握手镜头朝右看，远处坡上也要有草，不然天边露出一条褐土
    n=42000; x_=rg.uniform(24,95,n); y_=rg.uniform(-34,46,n); P=np.stack([x_,y_,G(x_,y_)],1); near.append(scatter('远草',gg,P,np.stack([rg.normal(-.05,.13,n),rg.normal(0,.13,n),rg.random(n)*6.28],1),rg.uniform(1.3,2.4,n),rg.choice(5,n,p=[.235,.235,.235,.235,.06])))
if os.environ.get('PLATE')=='1': # 主界面：镜头高，看得见两边，把坡顶铺满
    x_=rg.uniform(-46,62,120000); y_=-6+44*rg.random(120000); P=np.stack([x_,y_,G(x_,y_)],1); n=len(P); near.append(scatter('坡草',gg,P,np.stack([rg.normal(-.05,.13,n),rg.normal(0,.13,n),rg.random(n)*6.28],1),rg.uniform(.9,1.7,n),rg.choice(5,n,p=[.235,.235,.235,.235,.06]))); x_=rg.uniform(-46,62,5200); y_=-6+44*rg.random(5200); P=np.stack([x_,y_,G(x_,y_)],1); P=P[fbm(P[:,0]*.35,P[:,1]*.35,3)>.42]; n=len(P); near.append(scatter('坡花',fl,P,np.stack([rg.normal(0,.1,n),rg.normal(0,.1,n),rg.random(n)*6.28],1),rg.uniform(1.,1.7,n),rg.choice(6,n,p=[.2,.18,.18,.2,.16,.08]))); bpy.data.objects['温室'].hide_render=True
P=np.concatenate([strew(4200,-1,12,-21,31,1.1),strew(2600,-1,32,-40,36)]); P=P[(fbm(P[:,0]*.35,P[:,1]*.35,3)>.42)]; n=len(P); near.append(scatter('花',fl,P,np.stack([rg.normal(0,.1,n),rg.normal(0,.1,n),rg.random(n)*6.28],1),rg.uniform(.8,1.3,n),rg.choice(6,n,p=[.2,.18,.18,.2,.16,.08])))
rk=pbr('石','rock',1.1,1.,.03,.85,moss=.8,mossup=.6); near.append(scatter('石',[rock(k,rk,4) for k in range(3)],strew(60,-1,13,-20,30),rg.random((60,3))*np.array((.3,.3,6.28)),rg.uniform(.05,.3,60)))
for L_ in near+[fs]:
    for o in L_: o.cycles.use_motion_blur=False
# —— 八个孩子 ——
IDS=['tangtuan','hanhan','paipai','beibei','oudi','jiaxun','youyou','jiashuo']; RUN=dict(tangtuan=4.2,hanhan=4.6,paipai=4.,youyou=4.8,beibei=4.2,oudi=4.5,jiaxun=5.,jiashuo=3.4)
K={}
for k in IDS:
    a,ms,ac,Rt=kid(k)
    if os.path.exists(f'{FW}/clean_{k}.png'):
        for q_ in ms[0].data.materials[0].node_tree.nodes:
            if q_.type=='TEX_IMAGE' and q_.image.name.endswith('_color'): im_=bpy.data.images.load(f'{FW}/clean_{k}.png'); im_.colorspace_settings.name=q_.image.colorspace_settings.name; q_.image=im_
    LID=globals().setdefault('LID',{}); LID[k]=next(o for o in ms if o.data.shape_keys); a.animation_data_clear(); K[k]=dict(a=a,R=Rt,ms=ms,ac={q.split('.')[0]:v for q,v in ac.items()})
    if a.pose.bones: 
        for b in a.pose.bones: b.rotation_mode='QUATERNION'
for q in('idle','run','run_natural','walk'): K['hanhan']['ac'][q]=K['tangtuan']['ac'][q]
K['hanhan']['ac']['cheer']=K['tangtuan']['ac']['cheer']
def pose(k,act,sec):
    A=K[k]['ac'][act]; r=A.frame_range; f=r[0]+(sec*24)%max(1,(r[1]-r[0])); K[k]['a'].pose.apply_pose_from_action(A,evaluation_time=f); return np.array([[*b.rotation_quaternion,*b.location] for b in K[k]['a'].pose.bones])
def wide(k,act,ph,g,legs=1.2):
    """把一个循环动作的手臂、腿的摆幅放大：以整圈的平均姿势为中心往外推"""
    if ('W',k,act) not in POS:
        n=24; A=K[k]['ac'][act]; T=(A.frame_range[1]-A.frame_range[0])/24.; P=np.array([pose(k,act,T*i/n) for i in range(n)]); r=P[0,:,:4]; s_=np.sign((P[...,:4]*r).sum(-1,keepdims=True)); s_[s_==0]=1; m=(P[...,:4]*s_).mean(0); POS['W',k,act]=m/np.linalg.norm(m,axis=1,keepdims=True)
    m=POS['W',k,act]; Q=pose(k,act,ph)
    for i,b in enumerate(K[k]['a'].pose.bones):
        w=g if b.name in('LeftArm','RightArm','LeftForeArm','RightForeArm') else legs if b.name in('LeftUpLeg','RightUpLeg','LeftLeg','RightLeg') else 0
        if w: a=Quaternion(m[i]); d=a.inverted()@Quaternion(Q[i,:4]); d=d if d.w>=0 else -d; Q[i,:4]=a@Quaternion(d.axis,d.angle*w)
    return Q
POS={}; LEAN=float(os.environ.get('LEAN','-.10')); HEAD=float(os.environ.get('HEAD','-.30'))
def mixp(a,b,t):
    if t<=0: return a
    if t>=1: return b
    s_=np.sign((a[:,:4]*b[:,:4]).sum(1,keepdims=True)); s_[s_==0]=1; q=a[:,:4]*(1-t)+b[:,:4]*s_*t; q/=np.linalg.norm(q,axis=1,keepdims=True); return np.concatenate([q,a[:,4:]*(1-t)+b[:,4:]*t],1)
# 每个人：起跑点 (x, 23.3 秒时的 y)、停下的 y、最后站的位置 (x,y)
LN=dict(beibei=(-2.02,-13.6,-3.35,(-1.05,22.3)),oudi=(-1.40,-14.2,-3.75,(-.25,21.8)),paipai=(-.74,-12.9,-3.35,(.55,22.4)),jiashuo=(.05,-18.45,-5.575,(1.26,20.85)),youyou=(.05,-13.2,-5.0,(1.58,20.9)),jiaxun=(.80,-11.6,-2.75,(2.45,22.3)),tangtuan=(1.42,-12.0,-3.3,(3.25,21.9)),hanhan=(2.24,-13.4,-2.9,(4.1,22.3)))
TE=99. if NW_ else 669/24.; TARR=30.55 # 27.875 秒切到最后一个镜头；30.55 秒跑到坡顶站住
NW_ and LN.update(beibei=(-1.78,-13.6,-3.05,(-1.05,22.3)),oudi=(-1.22,-14.2,-3.75,(-.25,21.8)),paipai=(-.74,-12.9,-3.75,(.55,22.4)),jiaxun=(.80,-11.6,-2.35,(2.45,22.3)),tangtuan=(1.36,-12.0,-3.75,(3.25,21.9)),hanhan=(2.12,-13.4,-3.05,(4.1,22.3))) # 前后错开，不排成一排
STOP=dict(youyou=24.92,paipai=25.08,beibei=25.30,oudi=25.16,tangtuan=25.24,hanhan=25.40,jiaxun=25.13,jiashuo=27.0); TURN=dict(youyou=.42,paipai=.50,beibei=.40,oudi=.34,tangtuan=.55,hanhan=.38,jiaxun=.46,jiashuo=.42)
GO={k:TE-.06+d for k,d in dict(youyou=0.,jiashuo=0.,paipai=-.02,beibei=.02,oudi=-.04,tangtuan=-.01,hanhan=-.03,jiaxun=-.06).items()}; RUN0=13.2 # 最后一个镜头里跑多远
def body(k,t):
    """返回 (x, y, 朝向, 跑的程度 0–1)；朝向 0 = 往 +Y"""
    x0,y0,ys,(xe,ye_)=LN[k]; ts=STOP[k]; v=(ys-y0)/(ts-.05-23.3); 
    if t<ts+.25: y=y0+v*(t-23.3); d=t-(ts-.35); y=y if d<0 else y0+v*(ts-.35-23.3)+v*(d-d*d/1.2 if d<.6 else .30); y=min(y,1e9); sp=1-float(ss(ts-.35,ts+.22,t))
    else: d=.6; y=y0+v*(ts-.35-23.3)+v*.30; sp=0.
    a=math.pi*float(ss(ts-.04,ts-.04+TURN[k],t))*(1 if k in('youyou','paipai','oudi','beibei') else -1) if k!='jiashuo' else 0.; x=x0; g0=GO[k]
    if t>=TE-.01:
        a=0.; d=max(0,t-g0+.06); T=TARR-g0-(.18 if k in('jiaxun','hanhan') else 0); D=RUN0+{'youyou':.0,'jiashuo':.0,'oudi':.5,'hanhan':-.5,'tangtuan':.3,'beibei':.2}.get(k,0.); yb=ye_-D; vm=D/(T-.55); s1=(vm*d*d/.8 if d<.4 else vm*(d-.2)); lim=T-.7; 
        if d>lim: e=min(d-lim,.7); s1=vm*(lim-.2)+vm*(e-e*e/1.4)
        y=yb+min(s1,D); u=float(ss(g0+.4,30.2,t)); x=x0+(xe-x0)*u; sp=float(ss(-.12,.12,d))*(1-float(ss(lim,lim+.6,d))); a=a-.9*(xe-x0)*(ss(g0+.4,29.1,t)-ss(29.1,30.2,t))*.12*float(d>0)
        if k in('youyou','jiashuo') and t>=TE-.01: x=x+(.33 if k=='youyou' else -.33)*float(1-u*.55)*1. ; y=y if k=='jiashuo' else y+0
    return x,y,a,sp
if True:
    y27=body('jiashuo',TE)[1]
E_={}
for k in('youyou','jiashuo'):
    e=bpy.data.objects.new('手_'+k,None); s.collection.objects.link(e); b=K[k]['a'].pose.bones['LeftForeArm' if k=='youyou' else 'RightForeArm']; c=b.constraints.new('IK'); c.target=e; c.chain_count=2; c.influence=0; E_[k]=(e,c)
e3=bpy.data.objects.new('佑佑右手',None); s.collection.objects.link(e3); c3=K['youyou']['a'].pose.bones['RightForeArm'].constraints.new('IK'); c3.target=e3; c3.chain_count=2; c3.influence=0
WAVE=dict(paipai=(25.30,28.,'call_signal_raise'),tangtuan=(25.45,28.,'call_signal_raise'),oudi=(25.38,28.,'call_signal_raise'),jiaxun=(25.45,28.,'call_signal_raise'))
DO=dict(tangtuan=(1.65,1.0),hanhan=(3.9,1.95),jiaxun=(3.1,-.25)) # 握手时后面的人退远一点，整个人在画面里、虚着
if NW_: WAVE={k:(a,29.5,c) for k,(a,b,c) in WAVE.items()}; WAVE['youyou']=(25.52,26.30,'call_signal_raise'); STOP.update(beibei=25.42,hanhan=25.55,oudi=25.05)
def kids_tick(t,f):
    for i,k in enumerate(IDS):
        A=K[k]['a']; x,y,a,sp=body(k,t); x+=1.6 if k=='tangtuan' and (SH=='C' if NW_ else 619<=f<=637) else 0.; y-=9. if SH=='B' and k=='jiashuo' else 0.; (x,y)=(x+DO[k][0],y+DO[k][1]) if D_SHOT and k in DO else (x,y); # 反打时别站在镜头跟前
        x1,y1,_,_=body(k,t-1/24); z=float(G(np.float64(x),np.float64(y))); v=math.hypot(x-x1,y-y1)*24; ph=K[k].setdefault('ph',i*.17); K[k]['ph']=ph=ph+v/RUN[k]/24*1.0
        R=wide(k,os.environ.get('RUNA','run'),ph,float(os.environ.get('GA','1.8')),1.25) if SH=='C' and k=='jiashuo' else pose(k,'run_natural' if k in('hanhan','paipai','beibei') else 'run',ph) if sp>0 else None; I=pose(k,'idle',t+i*1.7) if sp<1 else None; Q=R if I is None else I if R is None else mixp(I,R,sp)
        if t>30.5 and k in('tangtuan','hanhan','jiaxun','oudi'): c_={'tangtuan':30.55,'hanhan':30.75,'jiaxun':30.95,'oudi':31.05}[k]; Q=mixp(Q,pose(k,'cheer' if k in('tangtuan','hanhan') else 'call_signal_raise',t-c_+.3),float(ss(c_,c_+.3,t)))
        if t<TE-.01 and k in WAVE: c0,c1,w_=WAVE[k]; g_=float(ss(c0,c0+.30,t)*(1-ss(c1,c1+.3,t))); Q=mixp(Q,pose(k,w_,.25+(t-c0)*1.0),g_) if g_>0 else Q
        for b,q in zip(A.pose.bones,Q): b.rotation_quaternion=q[:4]; b.location=q[4:]
        H=A.pose.bones['Head']; N_=A.pose.bones['Neck']; s2=A.pose.bones['Spine2'] if 'Spine2' in A.pose.bones else A.pose.bones['Spine1']; br=(1-sp)*float(t>STOP[k]) if t<TE-.01 else (1-sp)
        s2.rotation_quaternion=s2.rotation_quaternion@Euler((.055*br*math.sin(t*13.+i*1.3),0,0)).to_quaternion(); s2.rotation_quaternion=s2.rotation_quaternion@Euler((-.16*math.exp(-((t-25.50)/.13)**2)*(NW_ and k=='youyou')+LEAN*sp*(k=='jiashuo' and NW_),0,0)).to_quaternion(); H.rotation_quaternion=H.rotation_quaternion@Euler((-.03*br*math.sin(t*13.+i*1.3),0,.10*br*math.sin(t*2.1+i*2.2))).to_quaternion() # 跑完喘气、歪头
        kb=LID[k].data.shape_keys.key_blocks['blink']; kb.value=max(math.exp(-((t-tb)/.05)**2) for tb in(24.7+i*.21,25.36+(i*.37)%.22,26.42+(i*.29)%.4,27.36+(i*.23)%.3,29.+i*.1)); kb.keyframe_insert('value',frame=f)
        if k=='youyou' and 25.2<t<TE-.01: H.rotation_quaternion=H.rotation_quaternion@Euler((.16*float(ss(25.2,25.8,t))+.09*math.sin(max(0,t-27.1)*11)*float(ss(27.1,27.25,t)*(1-ss(27.6,27.8,t))),0,0)).to_quaternion(); Sp=A.pose.bones['Spine1']; Sp.rotation_quaternion=Sp.rotation_quaternion@Euler((.40*float(ss(26.2,26.8,t)),0,0)).to_quaternion()
        if k=='youyou' and D_SHOT: H.rotation_quaternion=H.rotation_quaternion@Euler((float(os.environ.get('GAZE','-1.22'))*float(ss(26.52,27.02,t)),0,0)).to_quaternion() # 低头看着他的眼睛
        if k=='jiashuo' and D_SHOT: H.rotation_quaternion=H.rotation_quaternion@Euler((.34*float(ss(26.8,27.2,t)),0,0)).to_quaternion()
        if k=='jiashuo' and SH=='C': H.rotation_quaternion=H.rotation_quaternion@Euler((HEAD*sp,0,0)).to_quaternion()
        if k=='jiashuo' and 26.3<t<TE-.01 and SH!='C': H.rotation_quaternion=H.rotation_quaternion@Euler((-.14*float(ss(26.3,26.8,t)),0,0)).to_quaternion()
        cl=float(ss(26.88,27.02,t)) if t<TE-.01 else 1.
        if k in E_ and cl>0: # 手指合拢
            sd='Left' if k=='youyou' else 'Right'
            for b in A.pose.bones:
                if b.name.startswith(sd+'Hand') and b.name[-1] in '123' and 'Thumb' not in b.name: b.rotation_quaternion=b.rotation_quaternion@Euler((CURL*cl,0,0)).to_quaternion()
        for b in A.pose.bones: b.keyframe_insert('rotation_quaternion',frame=f)
        A.pose.bones['Hips'].keyframe_insert('location',frame=f); Rt=K[k]['R']; Rt.rotation_mode='XYZ'; key(Rt,f,location=(x,y,z-.012),rotation_euler=(0,0,math.pi+a))
    # 握手
    yx,yy,_,_=body('youyou',t); jx,jy,_,_=body('jiashuo',t); gz=float(G(np.float64(yx),np.float64(yy))); reach=float(ss(26.05,26.62,t)); hold=float(ss(26.62,26.98,t)); cut=t>=TE-.01
    if not cut:
        rest=np.array((yx+.17,yy-.36,gz+.66)); sw=.035*math.sin(max(0,t-27.02)*9.5)*float(ss(27.02,27.2,t))*(1-.75*float(ss(27.5,28.1,t))*NW_); meet=np.array((yx+.12,yy-.275,gz+.625+sw)); key(E_['youyou'][0],f,location=rest*(1-hold)+meet*hold+np.array((0,0,.05))*(1-reach)); jm=np.array((yx+.13,yy-.345,gz+.55+sw)); jr=np.array((jx+.16,jy+.24,gz+.50)); q=float(ss(26.5,26.97,t)); key(E_['jiashuo'][0],f,location=jr*(1-q)+jm*q); inf=(reach,float(ss(26.45,26.8,t)))
    else: mid=np.array(((yx+jx)/2,(yy+jy)/2-.02,gz+.53+.03*math.sin(t*17))); r_=float(ss(30.9,31.2,t)); key(E_['youyou'][0],f,location=mid+np.array((.05,0,0))); key(E_['jiashuo'][0],f,location=mid+np.array((-.05,0,-.01))); inf=(.95,.95)
    key(e3,f,location=(yx-.20,yy+.05,gz+.55)); c3.influence=reach if not cut else 0.; c3.keyframe_insert('influence',frame=f)
    for (e,c),v in zip(E_.values(),inf): c.influence=v; c.keyframe_insert('influence',frame=f)
LV=light_leaf(5.,.17); CURL=float(os.environ.get('CURL','.7')); gz=lambda x,y:float(G(np.float64(x),np.float64(y)))
D=[rg.normal(0,.05,3)+(0,0,0) for _ in range(2)]
def leafpos(t):
    if t<24.45: q=(t-23.3)/1.15; return np.array((1.05-.55*q,-13.6+3.6*q,gz(1,-12)+.62-.42*q+.05*math.sin(t*6)))
    if t<TE-.01: q=t-24.45; return np.array((-.9+.35*math.sin(q*1.7),-6.8+1.0*q,gz(0,-5)+1.9+.12*math.sin(t*3)))
    q=t-TE; yk=body('paipai',t)[1]; return np.array((1.9+.9*math.sin(q*1.3),yk+2.5+3.*q,3.0+1.3*q+.3*math.sin(q*3)))
def tick(t,f):
    kids_tick(t,f); key(LV,f,location=leafpos(t)+np.array((0,0,1.1 if D_SHOT else 0.)),rotation_euler=(.5+.5*math.sin(t*4),.7*math.sin(t*3.1),t*2.1)); T=lambda f_:f_/24.
    if NW_: f={'B':600,'C':630,'D':650}[SH]
    if f<586: # A 贴地：脚步
        if FT_: q=(t-23.3)/1.15; y_=-12.6+3.2*q; return dict(p=(3.25-.2*q,y_,gz(3.2,y_)+.33),l=(.9,y_+1.2+.5*q,gz(.9,y_+1.2)+.17),fov=44,focus=1.8,f=4.,roll=.03)
        q=(t-23.3)/1.15; p=(2.75-.25*q,-12.7+3.3*q,gz(2.6,-12.7+3.3*q)+.30); l=(.2,-10.9+3.9*q,gz(.2,-11+4*q)+.36); return dict(p=p,l=l,fov=50,focus=2.2,f=2.2,roll=.03)
    if f<619: # B 跟在后面，佑佑停下回头；七个人都在画面里
        q=(t-24.42)/(1.95 if NW_ else 1.36); e_=math.exp(-max(0,t-24.417)/.125); y_=-11.9+2.55*q-2.6*e_; p=(-.46+.22*q+1.15*e_,y_,gz(-.4,y_)+1.02-.05*q-.52*e_); l=(.04+.9*e_,-4.2,gz(0,-4.2)+.98-.10*e_); return dict(p=p,l=l,roll=.045*e_,fov=(45. if NW_ else 43.6)-1.6*q+5*e_,focus=float(np.hypot(p[0]-.05,p[1]-body('youyou',t)[1])),f=2.8)
    if f<638: # C 反打：还有一个在后面追
        q=(t-25.46)/1.2 if NW_ else (t-25.79)/.8; jy=body('jiashuo',t)[1]; p=(1.05-.25*q,-3.15-.2*q,gz(1,-3.2)+1.12); l=(-.05,jy,gz(0,jy)+.62); return dict(p=p,l=l,fov=34,focus=float(math.hypot(p[0],p[1]-jy)),f=1.6)
    if f<669: # D 伸手、握住，两张脸都完整，握住以后再停大半秒
        q=float(ss(26.58,27.15,t)); r_=float(ss(27.1,27.9,t)); p=(-2.62+.40*q-.06*r_,-6.45+.52*q,gz(-2,-6)+1.02-.14*q); l=(-.05-.02*q,-5.24-.05*q,gz(0,-5.4)+.86-.09*q); return dict(p=p,l=l,fov=45-2.5*q-(5.5*float(ss(27.0,28.6,t)) if NW_ else 1.5*r_),focus=float(np.linalg.norm(np.array(p)-(-.12,-5.35,gz(0,-5.4)+.75))),f=3.2)
    # E 跟在八个孩子身后升起，孩子一直在画面下方；坡顶后面，整座岛慢慢露出来
    yk=body('paipai',t)[1]-.4; d,h,pt,fv,cx_=path([(27.8,(6.0,1.35,.5,47,.15)),(28.35,(7.4,2.0,-3.5,51,.10)),(29.0,(9.2,3.9,-10.,57,-.05)),(29.6,(10.2,4.6,-11.5,59,-.30)),(30.3,(10.7,4.0,-8.0,58,-.55)),(31.2,(10.6,3.2,-3.4,56,-.62)),(32.1,(10.5,2.95,-2.6,56,-.62))],t); y_=yk-d; p=np.array((cx_,y_,gz(cx_,yk)+h)); l=p+np.array((-.010,1.,math.tan(math.radians(pt))))*60.; return dict(p=tuple(p),l=tuple(l),fov=float(fv),focus=14.,f=9.)
if os.environ.get('PLATE')=='1': # 主界面的背景：同一片山谷，没有孩子和光之叶，镜头略抬高
    for k in IDS:
        for o in K[k]['ms']: o.hide_render=True
    LV.hide_render=True; tick0=tick; PX_,PY_,PZ_,PP,PYW,PF=[float(v) for v in os.environ.get('PCAM','-30,20,26,-5,3,60').split(',')]
    def tick(t,f): tick0(t,f); p=np.array((PX_,PY_,PZ_)); a_=math.radians(PYW); return dict(p=tuple(p),l=tuple(p+np.array((math.sin(a_),math.cos(a_),math.tan(math.radians(PP))))*60.),fov=PF)
def beams(im,f):
    """阳光穿过云缝的光束：从太阳位置往外拉"""
    if f<669: return im
    import cv2; h,w_=im.shape[:2]; p,R,fov=cam_basis(cam); q=.55+1.05*float(ss(29.3,30.8,f/24.)); sp=R.T@SUN; tn=math.tan(math.radians(fov)/2)
    if sp[2]<.05: return im
    sx=(sp[0]/sp[2]/tn+1)/2*w_/4; sy=(1-sp[1]/sp[2]/tn*w_/h)/2*h/4; b=cv2.resize(np.clip(im-.9,0,5),(w_//4,h//4),interpolation=cv2.INTER_AREA); o=np.zeros_like(b); n=36
    for i in range(n): k=1+i/n*1.6; o+=cv2.warpAffine(b,np.float32([[k,0,sx*(1-k)],[0,k,sy*(1-k)]]),(w_//4,h//4),borderMode=cv2.BORDER_CONSTANT)*(.94**i)
    yy=np.linspace(0,1,h,dtype=np.float32)[:,None,None]; low=1-.68*ss(.50,.80,yy).astype(np.float32) if E_SHOT else 1.; return im+cv2.resize(cv2.GaussianBlur(o,(0,0),2),(w_,h))*((.009 if os.environ.get('PLATE')=='1' else .020)*q*low*np.array((1,.80,.52),np.float32))
if os.environ.get('PLATE')=='1' and os.environ.get('MASK'): # 主界面底图的动态遮罩：水 1、坡草 2、樱花 3、树 4；天空看深度
    for m_ in bpy.data.materials: n_=m_.name; m_.pass_index=1 if n_.startswith('岛水') else 2 if n_.startswith(('草','干草','茎','白瓣','黄瓣','蓝瓣','红瓣','蕊','坡土')) else 3 if n_.startswith('樱') else 4 if n_.startswith(('林','松')) else 0
    bake(766,768,tick,cam,()); s.frame_set(767); v_=s.view_layers[0]; v_.use_pass_material_index=True; v_.use_pass_z=True; s.cycles.samples=1; s.cycles.use_denoising=False; s.render.use_motion_blur=False; cam.data.dof.use_dof=False; s.render.resolution_x=1920; s.render.resolution_y=1080; s.cycles.pixel_filter_type='BOX'; s.cycles.filter_width=.01; s.render.image_settings.color_depth='32'; render('/tmp/plate_mask.exr'); import OpenEXR
    with OpenEXR.File('/tmp/plate_mask.exr') as f_: D_={n:c.pixels for p_ in f_.parts for n,c in p_.channels.items()}
    g_=lambda k:next((lambda v:v if v.ndim==2 else v[...,0])(D_[n]) for n in D_ if k in n); np.savez_compressed(FW+'/isles/mmap.npz',mi=np.rint(g_('Material Index')).astype(np.uint8),z=g_('Depth').astype(np.float32)); print('底图遮罩'); sys.exit()
if len(sys.argv)>1 and sys.argv[1]=='pano':
    for k in IDS:
        for o in K[k]['ms']: o.hide_render=True
    LV.hide_render=True; cam.data.type='PANO'; cam.data.panorama_type='EQUIRECTANGULAR'; look(cam,(0,34,9),(0,100,9)); cam.data.dof.use_dof=False; cam.data.type='PANO'; s.render.resolution_x=2560; s.render.resolution_y=1280; s.cycles.samples=10; print(render('/tmp/pano.exr')); import cv2; im,_=post.read('/tmp/pano.exr'); cv2.imwrite(FW+'/island_env.hdr',np.minimum(im,30)[...,::-1])
elif len(sys.argv)>1 and sys.argv[1]=='proj': # 八颗光点从谁身上起飞：给 title.py 用
    ts=[29.42+i*.10 for i in range(8)]; fs_=[int(round(t*24)) for t in ts]; bake(min(fs_)-1,max(fs_)+1,tick,cam,()); from bpy_extras.object_utils import world_to_camera_view as wc
    for k,f in zip(IDS_LR:=['beibei','oudi','paipai','jiashuo','youyou','jiaxun','tangtuan','hanhan'],fs_): s.frame_set(f); bpy.context.view_layer.update(); A=K[k]['a']; v=wc(s,cam,A.matrix_world@A.pose.bones['Spine1'].head); print('PROJ',k,f,round(v.x,4),round(1-v.y,4))
elif len(sys.argv)>1 and sys.argv[1]=='uv': # 屏幕上某一点在贴图的哪里：uv 帧 名字 x y（0–1）
    f=int(sys.argv[2]); bake(f-1,f+1,tick,cam,()); s.frame_set(f); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); o=[q for q in K[sys.argv[3]]['ms'] if len(q.data.polygons)>5000][0]; e=o.evaluated_get(dg); me=e.to_mesh(); p,R,fov=cam_basis(cam); tn=math.tan(math.radians(fov)/2); from mathutils import Vector; from mathutils.bvhtree import BVHTree; M=np.array(o.matrix_world); V=np.array([v.co for v in me.vertices])@M[:3,:3].T+M[:3,3]; bv=BVHTree.FromPolygons([Vector(v) for v in V],[tuple(q.vertices) for q in me.polygons]); uvl=me.uv_layers[0].data
    for a_ in sys.argv[4:]:
        X,Y=map(float,a_.split(',')); D_=R[:,2]+R[:,0]*(X*2-1)*tn+R[:,1]*(1-Y*2)*tn*9/16; h=bv.ray_cast(Vector(p),Vector(D_/np.linalg.norm(D_))); print('UV',a_,h[2],[ (round(uvl[l].uv[0]*2048),round((1-uvl[l].uv[1])*3072)) for l in me.polygons[h[2]].loop_indices] if h[2] is not None else None)
elif len(sys.argv)>1 and sys.argv[1]=='feet': # 每帧两只脚离地多高、离镜头多远：给 score.py 对脚步声用（feet 输出.json）
    import json; a_,b_={'B':(586,624),'C':(611,639),'D':(637,684)}[SH] if NW_ else (F0,600); bake(a_,b_,tick,cam,()); O_=[]
    for f in range(a_,b_+1):
        s.frame_set(f); bpy.context.view_layer.update(); cp,R_,fv=cam_basis(cam)
        for k in IDS:
            A=K[k]['a']; sp=body(k,f/24.)[3]
            for sd in('Left','Right'): v=np.array(A.matrix_world@A.pose.bones[sd+'Foot'].head); d_=R_.T@(v-cp); O_.append((f,k,sd,round(float(v[2]-G(np.float64(v[0]),np.float64(v[1]))),4),round(float(np.linalg.norm(v-cp)),2),round(float(d_[0]/max(.05,abs(d_[2]))/math.tan(math.radians(fv)/2)),2),bool(d_[2]>0),round(float(sp),2)))
    json.dump(O_,open(sys.argv[2],'w')); print('脚',len(O_))
elif len(sys.argv)>1 and sys.argv[1]=='hand':
    bake(640,656,tick,cam,(658,)); s.frame_set(652); bpy.context.view_layer.update()
    for k,sd in(('youyou','Left'),('jiashuo','Right')):
        A=K[k]['a']; print('HAND',k,'根',[round(v,3) for v in K[k]['R'].location],{b:[round(v,3) for v in (A.matrix_world@A.pose.bones[sd+b].head)] for b in('Arm','ForeArm','Hand','HandMiddle1','HandMiddle4')},'头',[round(v,3) for v in A.matrix_world@A.pose.bones['Head'].head],'目标',[round(v,3) for v in E_[k][0].location])
elif __name__=='__main__': go('hill'+(SH if NW_ else ''),*({'B':(586,624),'C':(611,639),'D':(637,684)}[SH] if NW_ else (F0,F1)),tick,cam,lambda f:dict(fx=lambda im:beams(im,f),ev=.15+(.22*float(ss(29.2,30.8,f/24.)) if E_SHOT else 0.),bl=.10,vig=.22 if not E_SHOT else .14,sat=1.24),blur=.4,cuts=() if NW_ else (585,618,637,668))
