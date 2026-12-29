"""04a 雪山（17.95–19.9 秒）：花瓣成雪 → 穿过雪松 → 沿山脊疾驰，脚下万丈云海 → 扎进云里"""
from run import *
F0,F1=406,472; clear(); s,cam=setup(spp=8,bounces=4,ao_dist=10); rg=np.random.default_rng(23); SUN=np.array((-.66,.50,.34)); SUN/=np.linalg.norm(SUN)
skyenv(FW+'/sea_sky.hdr',SUN,(1.0,.66,.44),(.045,.16,.52),(2.6,1.2,.34),.5,pos=(0,0,560),z0=-140.,z1=230.,cover=.76,suncol=(3.1,2.1,1.25),top=(.20,.29,.50),bot=(.10,.14,.26),steps=160); sunlamp(SUN,8.5,.01,(1,.83,.62)); sunlamp((.5,-.5,.7),4.6,.5,(.78,.86,1.))
YR=70. # 出林子、上山脊
cx=lambda y:9*np.sin(y*.021)*ss(40,110,y); crest=lambda y:.30*np.clip(y,-60,YR)+34*ss(YR,YR+190,y)+13*(ridged(y*.021+3,y*0+1.5,4)-.4)*ss(YR-10,YR+40,y)
def H(x,y):
    d=x-cx(y); k=ss(YR-25,YR+30,y); w_=np.abs(d)+5*(fbm(y*.05,d*.05,3)-.5)*k; b=.30*np.clip(y,-60,YR)+2.2*(fbm(x*.05,y*.05,4)-.5)*2+.35*(fbm(x*.4,y*.4,3)-.5)+.018*np.clip(np.abs(x)-7,0,60)**1.6; a=crest(y)-1.18*np.maximum(np.sqrt(w_**2+2.2)-1.5,0)-10*(1-ridged(x*.022+3,y*.022,6))*ss(2,40,np.abs(d))*1.7+.5*(fbm(x*.3,y*.3,4)-.5); return b*(1-k)+a*k
m,t=mat('雪'); geo=t.n('ShaderNodeNewGeometry'); up=t.n('ShaderNodeSeparateXYZ',{0:geo.outputs['Normal']}).outputs[2]; P_=geo.outputs['Position']; rc_,rh=tex(t,'rock',.09,P_); nz=t.n('ShaderNodeTexNoise',{0:P_,2:.35,3:7.,4:.6}).outputs[0]; k=t.rng(t.math('ADD',up,t.math('MULTIPLY',t.math('ADD',t.math('SUBTRACT',nz,.5),t.math('MULTIPLY',t.math('SUBTRACT',rh,.5),-.5)),.42)),.60,.70); t.set(t.b,'Base Color',t.mix(k,t.mix(1.,rc_,(.62,.60,.62),'MULTIPLY'),(.86,.90,.96))); t.set(t.b,'Roughness',t.math('MULTIPLY_ADD',k,-.25,.85)); t.set(t.b,'Subsurface Weight',0.); wn=t.n('ShaderNodeTexNoise',{0:t.n('ShaderNodeMapping',{0:P_,3:(.7,2.4,1.)}),2:1.6,3:5.}).outputs[0]; t.set(t.b,'Normal',t.n('ShaderNodeBump',{'Strength':.6,'Distance':.35,'Height':t.mix(k,rh,t.math('MULTIPLY',wn,.35))})); t.set(t.b,'Sheen Weight',.1)
grid(dense(-190,190,.35,6.,0,30),np.arange(-46,430,.55),H,m)
# 雪松：针叶 + 压着的雪
bark=pbr('松皮','bark',.6,1.,.03,.9,tint=(.9,.8,.75)); nm,nt=mat('雪针'); a=nt.attr('rnd').outputs['Fac']; g=nt.n('ShaderNodeNewGeometry'); uz=nt.n('ShaderNodeSeparateXYZ',{0:g.outputs['True Normal']}).outputs[2]; bk=nt.n('ShaderNodeNewGeometry').outputs['Backfacing']; no=nt.n('ShaderNodeTexNoise',{0:nt.n('ShaderNodeTexCoord').outputs['Object'],2:1.5,3:4.}).outputs[0]; sn=nt.math('MULTIPLY',nt.rng(nt.math('ADD',nt.math('MULTIPLY',a,.45),no),.44,.70),.95); nt.set(nt.b,'Base Color',nt.mix(sn,nt.mix(a,(.030,.066,.044),(.070,.115,.070)),(.84,.89,.96))); nt.set(nt.b,'Roughness',.6); nt.set(nt.out,0,nt.n('ShaderNodeMixShader',{0:.18,1:nt.b,2:nt.n('ShaderNodeBsdfTranslucent',{0:nt.mix(sn,(.06,.12,.05),(.8,.85,.95))})}))
CN=[conifer(k+1,bark,nm,[12,15,9.5][k],[.22,.27,.18][k],.40,[2.7,3.0,2.2][k],1.15) for k in range(3)]; pts=[]
for _ in range(2600):
    x=rg.uniform(-60,60); y=rg.uniform(-30,YR+14)
    if abs(x-float(cx(np.float64(y)))-.6*math.sin(y*.09))<3.0 or any((x-q[0])**2+(y-q[1])**2<(3.4 if abs(x)<12 else 4.4)**2 for q in pts): continue
    pts.append((x,y))
for _ in range(900):
    y=rg.uniform(YR+14,400); x=float(cx(np.float64(y)))+(1 if rg.random()<.5 else -1)*rg.uniform(26,110)
    if all((x-q[0])**2+(y-q[1])**2>25 for q in pts[-300:]): pts.append((x,y))
P=np.array(pts); P=P[~((P[:,1]>57)&(np.abs(P[:,0]-cx(P[:,1])-1.6)<4.7))]; n=len(P); print('雪松',n); z=H(P[:,0],P[:,1]); sc=[scatter('松',CN,np.stack([P[:,0],P[:,1],z-.25],1),np.stack([rg.normal(0,.03,n),rg.normal(0,.03,n),rg.random(n)*6.28],1),rg.uniform(.65,1.3,n)*(1+.0*z))]
rk=pbr('雪石','rock',.4,1.,.1,.85,tint=(.65,.63,.65)); y=rg.uniform(YR+10,400,260); x=cx(y)+rg.normal(0,1,260)*9; sc.append(scatter('石',[rock(k,m,5,.5,.8,cuts=14) for k in range(4)],np.stack([x,y,H(x,y)-.3],1),rg.random((260,3))*6.28,rg.uniform(.5,2.8,260)))
for L in sc:
    for o in L: o.cycles.use_motion_blur=False
# 飘雪
n=26000; y=rg.uniform(-24,300,n); import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=1,radius=1); me=bpy.data.meshes.new('雪花'); b.to_mesh(me); b.free(); fm,ft=mat('雪花'); ft.set(ft.b,'Base Color',(.95,.97,1.)); ft.set(ft.b,'Emission Color',(.9,.95,1.)); ft.set(ft.b,'Emission Strength',.35); me.materials.append(fm); fo=bpy.data.objects.new('雪花',me); SF=scatter('飘雪',[fo],np.stack([cx(y)+rg.normal(0,5.5,n),y,np.where(y<YR,.30*y,crest(y))+rg.uniform(0,11,n)],1),S=rg.uniform(.006,.020,n))[0]
# 12-28：帧号改用成片帧号 N；t=N/24+.708。林子 0.8 秒，出林以后山脊多飞 1.2 秒，看得见雪脊和脚下的云海，再扎进云里
TT=lambda f:f/24.+17/24.
CY=lambda t:float(path([(17.3,40.),(17.6,43.6),(17.9,47.5),(18.3,53.),(18.65,58.5),(18.95,65.),(19.25,73.),(19.7,87.),(20.1,101.),(20.45,115.)],t))   # 12-29 晚：用户说太快、看不清，路程缩到原来的三分之一，时长不变
LV=light_leaf(7.,.26)
def tick(t,f):
    key(SF,f,location=(-.8*(t-18),0,-1.1*(t-18))); y=CY(t); yl=CY(t)+13+14*float(ss(18.8,19.2,t)); X=lambda q:float(cx(np.float64(q)))+.6*math.sin(q*.09)*(1-float(ss(YR-20,YR+10,q))); sd=float(ss(19.0,19.35,t)); hz=lambda q:max(float(crest(np.float64(q+d_))) if q+d_>YR+20 else float(H(np.float64(X(q+d_)),np.float64(q+d_))) for d_ in(-6,-3,0,3,6,9)); 
    z=np.mean([hz(y+d) for d in(-8,-4,0,4,8)])+2.3+1.7*sd+3.5*float(ss(19.1,19.5,t))+13*float(ss(19.9,20.4,t)); zl=np.mean([hz(yl+d) for d in(-10,0,10)])+2.6-6.*sd*(1-float(ss(20.0,20.35,t)))+22*float(ss(19.95,20.4,t)); p=(X(y)+3.4*sd,y,z); l=(X(yl)-2.0*sd,yl,zl); d=X(y+8)-X(y-4); q_=y+7.5; key(LV,f,location=(X(q_)+.7*math.sin(t*4.2),q_,z+(zl-z)*.5+.35*math.sin(t*5)),rotation_euler=(.6+.5*math.sin(t*4),.8*math.sin(t*3.3),t*3.)); return dict(p=p,l=l,fov=float(64+6*sd),roll=float(-.05*d-.13*sd*(1-float(ss(19.9,20.3,t)))))
import flight; from cloud import clouds
def fx(im,f):
    t=(f+5.5)/24.; q=float(ss(19.12,19.60,t))
    if q>0: # 真的体积云扑上来：先是几缕，再把山脊吞掉
        p,R,fov=cam_basis(cam); h,w=im.shape[:2]; c=sum(clouds(w,h,o,R,fov,None,sun=(-.60,.62,.27),t=20.8,seed=f,far=60.+900*q,**flight.SUNC,**{**flight.par(t),'cover':.52+.18*q,'dens':.012*(.05+.95*q**2.2)}) for o in flight.subs(t))/len(flight.subs(t)); T=c[...,3:]; g=float(ss(19.36,19.54,t)); import cv2; bl=lambda x:cv2.GaussianBlur(x.astype(np.float32),(0,0),w/9); cl=bl(c[...,:3])/np.maximum(bl(1-T[...,0]),.05)[...,None]; im=flight.wisps(im*T*(1-g)+cl*(T*g)+c[...,:3],t) # 雪脊一进云就不再露出来
    return im.astype(np.float32)
go('snow2',F0,F1,lambda t,f:tick(TT(f),f),cam,lambda f:dict(fx=lambda im:fx(im,f),ev=.35+flight.EV((f+5.5)/24.),bl=.12,vig=.22,sat=1.2),blur=.28)
