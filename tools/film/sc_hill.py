"""05 还差一个人（23.3–28 秒）+ 06 奇幻岛（28–32 秒）。+Y 是山顶方向"""
from run import *; from skyparts import *
F0,F1=558,769; clear(); s,cam=setup(spp=8,bounces=4,ao_dist=12); s.render.fps=24; rg=np.random.default_rng(31); SUN=np.array((-.58,.66,.40)); SUN/=np.linalg.norm(SUN); skyenv(FW+'/hill_sky.hdr',SUN,(1.0,.66,.42),(.06,.19,.55),(2.4,1.15,.38),.5,mode=1,z0=560.,z1=1000.,scale=950.,cover=.50,dens=.022,ds=130.,da=.48,suncol=(4.6,3.1,1.8),top=(.27,.36,.56),bot=(.20,.23,.32),far=16000.,steps=110); sunlamp(SUN,9.,.012,(1,.80,.56)); sunlamp((.45,-.8,.55),1.5,.35,(.86,.92,1.))
rv=lambda y:150*np.sin(y*.0055+.6)+70*np.sin(y*.013)-60
def G(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); up=np.where(y<0,-.13*np.abs(y)**1.02,.012*y)+.16*(fbm(x*.22,y*.22,4)-.5)*2+1.2*(fbm(x*.03,y*.03,3)-.5); e=ss(25,210,y+26*(fbm(x*.02,3+y*0,3)-.5)*2+np.abs(x)*.25); e=np.maximum(e,ss(60,260,np.abs(x))*.96)
    pl=-86+20*(fbm(x*.005,y*.005,5)-.45)+7*(fbm(x*.02,y*.02,4)-.5); m=ss(900,2100,y+260*(fbm(x*.002,1.3+y*0,3)-.5)*2-np.abs(x)*.05); m=m*(1-.8*np.exp(-((x-rv(y))/260)**2)*ss(2300,1200,y)); pl=pl+m*540*ridged(x*.0011+5.2,y*.0011+2.4,7,.44)**1.1+70*ss(500,1300,y)*fbm(x*.004,y*.004,4)*ss(120,420,np.abs(x-rv(y)))
    wd=15+26*ss(1500,300,y); d=np.abs(x-rv(y)); pl=pl*(1-0)+0; pl=np.where(d<wd*2.6,np.minimum(pl,-93+7.5*ss(wd*.75,wd*2.6,d)+np.maximum(pl+88,0)*ss(wd*1.2,wd*2.6,d)),pl); lk=np.hypot((x-390),(y-560)*1.25)/150; pl=np.where(lk<1.7,-95+(np.maximum(pl,-84)+95)*ss(.9,1.7,lk),pl)
    sea=ss(1500,2300,np.hypot(x*1.0,(y-700)*.62)+240*(fbm(x*.0022,y*.0022,4)-.5)*2); pl=pl-60*sea*(1-m*.9); return up*(1-e)+pl*e
soil=pbr('坡土','soil',.5,.6,.03,.85,tint=(1.0,1.15,.55))
g=grid(dense(-70,70,.16,2.2,0,16),np.concatenate([np.arange(-60,34,.16),np.arange(34,120,.9)]),G,soil,'坡')
m,t=mat('岛地'); geo=t.n('ShaderNodeNewGeometry'); px=t.n('ShaderNodeSeparateXYZ',{0:geo.outputs['Position']}); nr=t.n('ShaderNodeSeparateXYZ',{0:geo.outputs['Normal']}).outputs[2]; n1=t.n('ShaderNodeTexNoise',{0:geo.outputs['Position'],2:.012,3:8.,4:.62}).outputs[0]; n2=t.n('ShaderNodeTexNoise',{0:geo.outputs['Position'],2:.12,3:6.}).outputs[0]
gc=t.mix(n1,(.045,.085,.018),(.16,.19,.045)); rc_,rh=tex(t,'rock',.008,geo.outputs['Position']); c=t.mix(t.rng(nr,.80,.62),gc,t.mix(1.,rc_,(1.2,1.12,1.05),'MULTIPLY')); sn=t.math('MULTIPLY',t.rng(t.math('ADD',px.outputs[2],t.math('MULTIPLY',n1,160.)),150.,230.),t.rng(t.math('ADD',nr,t.math('MULTIPLY',n2,.3)),.66,.80)); c=t.mix(sn,c,(.84,.88,.95)); c=t.mix(t.rng(px.outputs[2],-89.0,-91.),c,(.42,.36,.25)); t.set(t.b,'Base Color',c); t.set(t.b,'Roughness',.9); t.set(t.b,'Specular IOR Level',.2); t.set(t.b,'Normal',t.n('ShaderNodeBump',{'Strength':.45,'Distance':9.,'Height':rh}))
grid(np.concatenate([np.arange(-3600,-700,24.),np.arange(-700,700,5.),np.arange(700,3600,24.)]),np.concatenate([np.arange(118,900,4.),np.arange(900,3400,8.)]),G,m,'岛')
W=water('岛水',(.008,.05,.06),.07,.25,.006,.03,flow=(0,0),dist=1.2); mesh('海',[(-60000,-3000,-89.2),(60000,-3000,-89.2),(60000,90000,-89.2),(-60000,90000,-89.2)],[(0,1,2,3)],W)
grid(np.concatenate([np.arange(-1500,-120,30.),np.arange(-120,120,3.),np.arange(120,1530,30.)]),np.concatenate([np.arange(-1700,-200,20.),np.arange(-200,-57,2.5)]),lambda x,y:G(x,y)+ss(-260,-900,y)*110*ridged(x*.0022,y*.0022+4,5)-.05,m,'后山')
# 远处的林子、樱花、雪松
lf=leafmat('林',(.028,.070,.012),(.10,.15,.028),.4,var=.07); pk=leafmat('樱',(.80,.42,.52),(.95,.72,.78),.5,.5,.2,(1.1,.95,1.),.03); dk=leafmat('松',(.014,.040,.018),(.035,.07,.03),.25)
FT=[clump(k,lf,320,5.,1.15) for k in range(3)]+[clump(9,pk,420,4.4,.85),clump(8,pk,420,4.4,.85)]
def spike(seed): g_=np.random.default_rng(seed); n=330; h=g_.random(n)**.8; a=g_.random(n)*6.28; r=2.6*(1-h)**.9*(.35+.65*g_.random(n)); P=np.stack([np.cos(a)*r,np.sin(a)*r,h*12],1); mb=MB(); blades(mb,P,np.stack([np.cos(a),np.sin(a),-.35*np.ones(n)],1),np.tile((0,0,1.),(n,1)),1.5*(1.15-h),.55,g_,0); o=mb.obj('松',dk); proto([o]); return o
FT+=[spike(1),spike(2)]
def put(n,x0,x1,y0,y1): x=rg.uniform(x0,x1,n); y=y0+(y1-y0)*rg.random(n)**1.35; z=G(x,y); return x,y,z
x,y,z=put(150000,-1500,1500,150,2300); q=1.5; sl=np.hypot(G(x+q,y)-z,G(x,y+q)-z)/q; den=fbm(x*.006+9,y*.006,4); hp=y<230; ok=(z>-84.5)&(sl<.85)&(z<215)&((den>.33)|(z>-20))&(np.hypot(x,y-60)>105); x,y,z,den=x[ok],y[ok],z[ok],den[ok]; xb,yb=rg.uniform(-900,900,16000),-165-800*rg.random(16000)**1.3; zb=G(xb,yb)+ss(-260,-900,yb)*110*ridged(xb*.0022,yb*.0022+4,5); kb=(fbm(xb*.008+3,yb*.008,3)>.42); x,y,z=np.concatenate([x,xb[kb]]),np.concatenate([y,yb[kb]]),np.concatenate([z,zb[kb]]); n=len(x); ch=(np.hypot((x+250)/1.5,(y-430)*.8)<120+60*(fbm(x*.02,y*.02,3)-.5)*2)|(np.hypot((x-160),(y-820)*.6)<70); hi=(z+60*rg.random(n)>40)&(y>0); I=np.where(hi,5+rg.integers(0,2,n),np.where(ch,3+rg.integers(0,2,n),rg.integers(0,3,n))); print('远树',n); fs=scatter('林',FT,np.stack([x,y,z+np.where(hi,-.5,3.2)],1),np.stack([np.zeros(n),np.zeros(n),rg.random(n)*6.28],1),rg.uniform(.7,1.5,n),I)
# 灯塔、玻璃温室（远处的小点）
wl=pbr('白墙','rock',.2,.3,.05,.7,tint=(1.9,1.85,1.75)); rd,rt=mat('红'); rt.set(rt.b,'Base Color',(.42,.05,.03)); lx,ly=300,470; mb=MB(); tube(mb,np.array([(lx,ly,z_) for z_ in np.linspace(-92,-52,8)]),np.linspace(6.5,4.2,8),20); tube(mb,np.array([(lx,ly,z_) for z_ in(-52,-51,-47,-46.9,-43,-41)]),np.array([5.4,5.4,3.6,4.4,2.2,.1]),20,mi=1); mb.obj('灯塔',[wl,rd])
r=rock(3,m,5,.4,.45,link=True); r.scale=(26,22,18); r.location=(lx,ly,-92)
gl,gt=mat('玻璃'); gt.set(gt.b,'Base Color',(.55,.75,.72)); gt.set(gt.b,'Roughness',.08); gt.set(gt.b,'Metallic',.25); mb=MB(); zz=float(G(-120,330)); a=np.linspace(0,1,9)*math.pi/2; tube(mb,np.array([(-120,330,zz+q_) for q_ in(0,9,*(9+17*np.sin(a)))]),np.array([17,17,*(17*np.cos(a)+.2)]),16); mb.obj('温室',[gl])
[fog(q_,(.56,.60,.68),1/8500.) for q_ in(m,W,lf,pk,dk,wl,rd,gl)]
# 近处草坡
gr=leafmat('草',(.035,.085,.012),(.14,.19,.035),.42,.5,.3); dry=leafmat('干草',(.22,.19,.07),(.36,.30,.12),.35,.6,.2); st=leafmat('茎',(.05,.11,.02),(.10,.17,.03),.3); wh=leafmat('白瓣',(.80,.80,.76),(.92,.90,.86),.35,.5,.2,(1,1,1),.0); ye,yt=mat('蕊'); yt.set(yt.b,'Base Color',(.80,.45,.03)); yl=leafmat('黄瓣',(.85,.55,.03),(.95,.70,.08),.4,.5,.2,(1,1,.8),.0); bl=leafmat('蓝瓣',(.12,.20,.62),(.25,.36,.80),.4,.5,.2,(1,1,1.1),.0); rdp=leafmat('红瓣',(.62,.05,.02),(.80,.12,.04),.45,.5,.2,(1.2,.8,.7),.0)
gg=[grass(k,gr,34,.20,.09,.0052) for k in range(4)]+[grass(7,dry,14,.27,.09,.0036)]; fl=[daisy(k,[st,wh,ye],.24,.024,13) for k in range(3)]+[daisy(5,[st,yl,ye],.20,.017,6,n=4),daisy(6,[st,bl,ye],.17,.011,5,n=6),daisy(7,[st,rdp,ye],.27,.034,5,n=2)]
def strew(n,x0,x1,y0,y1,pw=1.): x=rg.uniform(-1,1,n); x=np.sign(x)*np.abs(x)**pw*x1; y=rg.uniform(y0,y1,n); return np.stack([x,y,G(x,y)],1)
P=np.concatenate([strew(52000,-1,11,-21,32,1.25),strew(26000,-1,34,-44,40,1.)]); FT_=os.environ.get('FEET')=='1'; low=(np.abs(P[:,0]-(2.9 if FT_ else 2.35))<(.75 if FT_ else .5))&(P[:,1]>-13.6)&(P[:,1]<-8.6); keep=np.ones(len(P),bool) if FT_ else ~low; lowk=low[keep]; P=P[keep]; n=len(P); near=[scatter('草',gg,P,np.stack([rg.normal(-.05,.13,n),rg.normal(0,.13,n),rg.random(n)*6.28],1),rg.uniform(.65,1.35,n)*np.where(np.arange(n)<51000,1,1.35)*np.where(lowk&FT_,.34,1),rg.choice(5,n,p=[.235,.235,.235,.235,.06]))]
P=np.concatenate([strew(4200,-1,12,-21,31,1.1),strew(2600,-1,32,-40,36)]); P=P[(fbm(P[:,0]*.35,P[:,1]*.35,3)>.42)]; n=len(P); near.append(scatter('花',fl,P,np.stack([rg.normal(0,.1,n),rg.normal(0,.1,n),rg.random(n)*6.28],1),rg.uniform(.8,1.3,n),rg.choice(6,n,p=[.2,.18,.18,.2,.16,.08])))
rk=pbr('石','rock',1.1,1.,.03,.85,moss=.8,mossup=.6); near.append(scatter('石',[rock(k,rk,4) for k in range(3)],strew(60,-1,13,-20,30),rg.random((60,3))*np.array((.3,.3,6.28)),rg.uniform(.05,.3,60)))
for L_ in near+[fs]:
    for o in L_: o.cycles.use_motion_blur=False
# —— 八个孩子 ——
IDS=['tangtuan','hanhan','paipai','beibei','oudi','jiaxun','youyou','jiashuo']; RUN=dict(tangtuan=4.2,hanhan=4.6,paipai=4.,youyou=4.8,beibei=4.2,oudi=4.5,jiaxun=5.,jiashuo=3.4)
K={}
for k in IDS:
    a,ms,ac,Rt=kid(k); a.animation_data_clear(); K[k]=dict(a=a,R=Rt,ms=ms,ac={q.split('.')[0]:v for q,v in ac.items()})
    if a.pose.bones: 
        for b in a.pose.bones: b.rotation_mode='QUATERNION'
for q in('idle','run','run_natural','walk'): K['hanhan']['ac'][q]=K['tangtuan']['ac'][q]
def pose(k,act,sec):
    A=K[k]['ac'][act]; r=A.frame_range; f=r[0]+(sec*24)%max(1,(r[1]-r[0])); K[k]['a'].pose.apply_pose_from_action(A,evaluation_time=f); return np.array([[*b.rotation_quaternion,*b.location] for b in K[k]['a'].pose.bones])
def mixp(a,b,t):
    if t<=0: return a
    if t>=1: return b
    s_=np.sign((a[:,:4]*b[:,:4]).sum(1,keepdims=True)); s_[s_==0]=1; q=a[:,:4]*(1-t)+b[:,:4]*s_*t; q/=np.linalg.norm(q,axis=1,keepdims=True); return np.concatenate([q,a[:,4:]*(1-t)+b[:,4:]*t],1)
# 每个人：起跑点 (x, 23.3 秒时的 y)、停下的 y、最后站的位置 (x,y)
LN=dict(tangtuan=(1.35,-12.0,-2.9,(2.6,21.9)),hanhan=(1.95,-13.4,-2.5,(3.5,22.3)),jiaxun=(.45,-11.6,-1.9,(4.35,21.6)),paipai=(-.75,-12.9,-3.5,(-.05,21.6)),beibei=(-2.45,-13.6,-3.7,(-.95,22.2)),oudi=(-1.55,-14.2,-3.6,(.65,22.4)),youyou=(.05,-13.2,-5.0,(1.62,20.9)),jiashuo=(.05,-18.45,-5.575,(1.30,20.85)))
STOP=dict(youyou=24.95,paipai=25.2,beibei=25.25,oudi=25.32,tangtuan=25.42,hanhan=25.5,jiaxun=25.62,jiashuo=27.0)
GO=dict(youyou=27.42,jiashuo=27.42,paipai=27.40,beibei=27.44,oudi=27.38,tangtuan=27.41,hanhan=27.39,jiaxun=27.36)
def body(k,t):
    """返回 (x, y, 朝向, 跑的程度 0–1)；朝向 0 = 往 +Y"""
    x0,y0,ys,(xe,ye_)=LN[k]; ts=STOP[k]; v=(ys-y0)/(ts-.05-23.3); 
    if t<ts+.25: y=y0+v*(t-23.3); d=t-(ts-.35); y=y if d<0 else y0+v*(ts-.35-23.3)+v*(d-d*d/1.2 if d<.6 else .30); y=min(y,1e9); sp=1-float(ss(ts-.35,ts+.22,t))
    else: d=.6; y=y0+v*(ts-.35-23.3)+v*.30; sp=0.
    a=math.pi*float(ss(ts-.02,ts+.42,t)) if k!='jiashuo' else 0.; x=x0; g0=GO[k]
    if t>=27.44:
        a=0.; d=max(0,t-g0+.06); T=31.15-g0-(.25 if k in('jiaxun','hanhan') else 0); yb=y; D=ye_-yb; vm=D/(T-.55); s1=(vm*d*d/.8 if d<.4 else vm*(d-.2)); lim=T-.7; 
        if d>lim: e=min(d-lim,.7); s1=vm*(lim-.2)+vm*(e-e*e/1.4)
        y=yb+min(s1,D); u=float(ss(g0+.6,30.6,t)); x=x0+(xe-x0)*u; sp=float(ss(-.12,.12,d))*(1-float(ss(lim,lim+.6,d))); a=a-.9*(xe-x0)*(ss(g0+.6,29.2,t)-ss(29.2,30.6,t))*.12*float(d>0)
        if k in('youyou','jiashuo') and t>=27.45: x=x+(.33 if k=='youyou' else -.33)*float(1-u*.55)*1. ; y=y if k=='jiashuo' else y+0
    return x,y,a,sp
if True:
    y27=body('jiashuo',27.45)[1]
E_={}
for k in('youyou','jiashuo'):
    e=bpy.data.objects.new('手_'+k,None); s.collection.objects.link(e); b=K[k]['a'].pose.bones['LeftForeArm' if k=='youyou' else 'RightForeArm']; c=b.constraints.new('IK'); c.target=e; c.chain_count=2; c.influence=0; E_[k]=(e,c)
e3=bpy.data.objects.new('佑佑右手',None); s.collection.objects.link(e3); c3=K['youyou']['a'].pose.bones['RightForeArm'].constraints.new('IK'); c3.target=e3; c3.chain_count=2; c3.influence=0
def kids_tick(t,f):
    for i,k in enumerate(IDS):
        A=K[k]['a']; x,y,a,sp=body(k,t); x1,y1,_,_=body(k,t-1/24); z=float(G(np.float64(x),np.float64(y))); v=math.hypot(x-x1,y-y1)*24; ph=K[k].setdefault('ph',i*.17); K[k]['ph']=ph=ph+v/RUN[k]/24*1.0
        R=pose(k,'run_natural' if k in('hanhan','paipai','beibei') else 'run',ph) if sp>0 else None; I=pose(k,'idle',t+i*1.7) if sp<1 else None; Q=R if I is None else I if R is None else mixp(I,R,sp)
        if t>31.0 and 'cheer' in K[k]['ac'] and k!='paipai': Q=mixp(Q,pose(k,'cheer',t-31.0+.3),float(ss(31.0,31.3,t)))
        for b,q in zip(A.pose.bones,Q): b.rotation_quaternion=q[:4]; b.location=q[4:]
        H=A.pose.bones['Head']; N_=A.pose.bones['Neck']
        if k=='youyou' and 25.2<t<27.45: H.rotation_quaternion=H.rotation_quaternion@Euler((.16*float(ss(25.2,25.8,t)),0,0)).to_quaternion(); Sp=A.pose.bones['Spine1']; Sp.rotation_quaternion=Sp.rotation_quaternion@Euler((.40*float(ss(26.2,26.8,t)),0,0)).to_quaternion()
        if k=='jiashuo' and 26.3<t<27.45: H.rotation_quaternion=H.rotation_quaternion@Euler((-.14*float(ss(26.3,26.8,t)),0,0)).to_quaternion()
        cl=float(ss(26.88,27.02,t)) if t<27.45 else 1.-float(ss(31.0,31.2,t))*0
        if k in E_ and cl>0: # 手指合拢
            sd='Left' if k=='youyou' else 'Right'
            for b in A.pose.bones:
                if b.name.startswith(sd+'Hand') and b.name[-1] in '123' and 'Thumb' not in b.name: b.rotation_quaternion=b.rotation_quaternion@Euler((CURL*cl,0,0)).to_quaternion()
        for b in A.pose.bones: b.keyframe_insert('rotation_quaternion',frame=f)
        A.pose.bones['Hips'].keyframe_insert('location',frame=f); Rt=K[k]['R']; Rt.rotation_mode='XYZ'; key(Rt,f,location=(x,y,z-.012),rotation_euler=(0,0,math.pi+a))
    # 握手
    yx,yy,_,_=body('youyou',t); jx,jy,_,_=body('jiashuo',t); gz=float(G(np.float64(yx),np.float64(yy))); reach=float(ss(26.05,26.62,t)); hold=float(ss(26.62,26.98,t)); cut=t>=27.45
    if not cut:
        rest=np.array((yx+.17,yy-.36,gz+.66)); meet=np.array((yx+.12,yy-.275,gz+.625)); key(E_['youyou'][0],f,location=rest*(1-hold)+meet*hold+np.array((0,0,.05))*(1-reach)); jm=np.array((yx+.13,yy-.345,gz+.55)); jr=np.array((jx+.16,jy+.24,gz+.50)); q=float(ss(26.5,26.97,t)); key(E_['jiashuo'][0],f,location=jr*(1-q)+jm*q); inf=(reach,float(ss(26.45,26.8,t)))
    else: mid=np.array(((yx+jx)/2,(yy+jy)/2-.02,gz+.53+.03*math.sin(t*17))); r_=float(ss(30.9,31.2,t)); key(E_['youyou'][0],f,location=mid+np.array((.05,0,0))); key(E_['jiashuo'][0],f,location=mid+np.array((-.05,0,-.01))); inf=(.95,.95)
    key(e3,f,location=(yx-.20,yy+.05,gz+.55)); c3.influence=reach if not cut else 0.; c3.keyframe_insert('influence',frame=f)
    for (e,c),v in zip(E_.values(),inf): c.influence=v; c.keyframe_insert('influence',frame=f)
LV=light_leaf(5.,.17); CURL=float(os.environ.get('CURL','.7')); gz=lambda x,y:float(G(np.float64(x),np.float64(y)))
D=[rg.normal(0,.05,3)+(0,0,0) for _ in range(2)]
def leafpos(t):
    if t<24.45: q=(t-23.3)/1.15; return np.array((1.05-.55*q,-13.6+3.6*q,gz(1,-12)+.62-.42*q+.05*math.sin(t*6)))
    if t<27.45: q=t-24.45; return np.array((-.9+.35*math.sin(q*1.7),-6.8+1.0*q,gz(0,-5)+1.9+.12*math.sin(t*3)))
    q=(t-27.45); return np.array((.2+.8*math.sin(q*1.3),-2+7.6*q,3.6+1.6*q+.3*math.sin(q*3)))
def tick(t,f):
    kids_tick(t,f); key(LV,f,location=leafpos(t),rotation_euler=(.5+.5*math.sin(t*4),.7*math.sin(t*3.1),t*2.1)); T=lambda f_:f_/24.
    if f<586: # A 贴地：脚步
        if FT_: q=(t-23.3)/1.15; y_=-12.6+3.2*q; return dict(p=(3.25-.2*q,y_,gz(3.2,y_)+.21),l=(.6,y_+1.35+.5*q,gz(.6,y_+1.4)+.27),fov=46,focus=1.95,f=3.2,roll=.03)
        q=(t-23.3)/1.15; p=(2.75-.25*q,-12.7+3.3*q,gz(2.6,-12.7+3.3*q)+.30); l=(.2,-10.9+3.9*q,gz(.2,-11+4*q)+.36); return dict(p=p,l=l,fov=50,focus=2.2,f=2.2,roll=.03)
    if f<619: # B 跟在后面，佑佑停下回头
        q=(t-24.42)/1.36; p=(-.95+.25*q,-11.6+2.9*q,gz(-1,-11.6+2.9*q)+.95-.05*q); l=(.12,-4.4,gz(0,-4.4)+1.0); return dict(p=p,l=l,fov=42-4*q,focus=float(np.hypot(p[0]-.05,p[1]-body('youyou',t)[1])),f=2.0)
    if f<638: # C 反打：还有一个在后面追
        q=(t-25.79)/.8; jy=body('jiashuo',t)[1]; p=(1.05-.25*q,-3.15-.2*q,gz(1,-3.2)+1.12); l=(-.05,jy,gz(0,jy)+.62); return dict(p=p,l=l,fov=34,focus=float(math.hypot(p[0],p[1]-jy)),f=1.6)
    if f<659: # D 伸手、握住
        q=float(ss(26.58,27.2,t)); p=(-2.35+.72*q,-6.25+.60*q,gz(-2,-6)+1.0-.20*q); l=(-.05-.03*q,-5.26-.10*q,gz(0,-5.4)+.84-.17*q); return dict(p=p,l=l,fov=46-5*q,focus=float(np.linalg.norm(np.array(p)-(-.12,-5.43,gz(0,-5.4)+.72))),f=2.8)
    p=path([(27.4,(.35,-10.4,.95)),(28.0,(.3,-6.8,1.3)),(28.7,(.1,-.4,4.6)),(29.35,(-.3,7.2,7.4)),(30.1,(-.5,10.4,5.6)),(31.1,(-.6,11.2,3.4)),(32.1,(-.6,11.5,3.1))],t); l=path([(27.4,(.1,8,1.2)),(28.2,(0,18,1.6)),(28.9,(-.1,44,-3.)),(29.5,(.0,60,-7.)),(30.2,(-.6,70,-.5)),(31.1,(-1.2,70,.7)),(32.1,(-1.2,70,.6))],t); return dict(p=p,l=l,fov=float(48+12*ss(27.9,29.2,t)-4*ss(29.6,31.2,t)),focus=14.,f=9.)
def beams(im,f):
    """阳光穿过云缝的光束：从太阳位置往外拉"""
    if f<659: return im
    import cv2; h,w_=im.shape[:2]; p,R,fov=cam_basis(cam); q=float(ss(659,700,f)); sp=R.T@SUN; tn=math.tan(math.radians(fov)/2)
    if sp[2]<.05: return im
    sx=(sp[0]/sp[2]/tn+1)/2*w_/4; sy=(1-sp[1]/sp[2]/tn*w_/h)/2*h/4; b=cv2.resize(np.clip(im-.9,0,5),(w_//4,h//4),interpolation=cv2.INTER_AREA); o=np.zeros_like(b); n=36
    for i in range(n): k=1+i/n*1.6; o+=cv2.warpAffine(b,np.float32([[k,0,sx*(1-k)],[0,k,sy*(1-k)]]),(w_//4,h//4),borderMode=cv2.BORDER_CONSTANT)*(.94**i)
    return im+cv2.resize(cv2.GaussianBlur(o,(0,0),2),(w_,h))*.020*q*np.array((1,.80,.52),np.float32)
if len(sys.argv)>1 and sys.argv[1]=='pano':
    for k in IDS:
        for o in K[k]['ms']: o.hide_render=True
    LV.hide_render=True; cam.data.type='PANO'; cam.data.panorama_type='EQUIRECTANGULAR'; look(cam,(0,34,9),(0,100,9)); cam.data.dof.use_dof=False; cam.data.type='PANO'; s.render.resolution_x=2560; s.render.resolution_y=1280; s.cycles.samples=10; print(render('/tmp/pano.exr')); import cv2; im,_=post.read('/tmp/pano.exr'); cv2.imwrite(FW+'/island_env.hdr',np.minimum(im,30)[...,::-1])
elif len(sys.argv)>1 and sys.argv[1]=='hand':
    bake(640,656,tick,cam,(658,)); s.frame_set(652); bpy.context.view_layer.update()
    for k,sd in(('youyou','Left'),('jiashuo','Right')):
        A=K[k]['a']; print('HAND',k,'根',[round(v,3) for v in K[k]['R'].location],{b:[round(v,3) for v in (A.matrix_world@A.pose.bones[sd+b].head)] for b in('Arm','ForeArm','Hand','HandMiddle1','HandMiddle4')},'头',[round(v,3) for v in A.matrix_world@A.pose.bones['Head'].head],'目标',[round(v,3) for v in E_[k][0].location])
elif __name__=='__main__': go('hill',F0,F1,tick,cam,lambda f:dict(fx=lambda im:beams(im,f),ev=.15,bl=.10,vig=.22,sat=1.24),blur=.4,cuts=(585,618,637,658))
