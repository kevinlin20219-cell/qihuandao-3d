"""03a 星光湖（10.6–13.4 秒）：水下短暂安静 → 冲出水面 → 银河倒映、水母升起 → 灯塔光束扫过"""
from run import *; import cv2
F0,F1=254,323; clear(); s,cam=setup(spp=14,bounces=5,fgi=False); s.cycles.max_bounces=5; rg=np.random.default_rng(3)
# 夜空：星 + 银河
p=FW+'/night.hdr'
if not os.path.exists(p):
    w,h=6144,3072; a=((np.arange(w)+.5)/w-.5)*2*np.pi; e=(.5-(np.arange(h)+.5)/h)*np.pi; A,E=np.meshgrid(a,e); D=np.stack([np.sin(A)*np.cos(E),np.cos(A)*np.cos(E),np.sin(E)],-1); n=unit(np.cross((.05,.93,.36),(.80,-.25,.60))); u=unit(np.cross(n,(0,0,1.))); v=np.cross(n,u); lat=np.arcsin(np.clip(D@n,-1,1)); lon=np.arctan2(D@v,D@u); lat=lat+.05*(fbm(lon*3+9,lat*3,4)-.5)
    q=fbm(lon*7+50,lat*9+50,7); q2=fbm(lon*16+20,lat*22+70,6); band=np.exp(-(lat/.20)**2); core=np.exp(-(lat/.085)**2)*(.55+.45*np.cos(lon-1.2)); dk=ss(.46,.62,fbm(lon*5+7,lat*16+30,7))*np.exp(-((lat-.01)/.075)**2); mw=(band*.30*(q**1.6)*2.2+core*1.15*q2**1.3)*(1-.86*dk); im=np.array((.0035,.0075,.026))*(1+1.6*np.clip(1-np.abs(E)/.7,0,1))[...,None]+mw[...,None]*np.array((.34,.33,.46))*.80+(core*q2**3*(1-.8*dk))[...,None]*np.array((.70,.40,.26))*1.3+(np.exp(-(np.maximum(E,0)/.11))[...,None]*np.array((.022,.050,.085)))
    im=im.astype(np.float32); N=26000; dd=unit(rg.normal(0,1,(N,3))); k=rg.random(N)<.42; dd[k]=unit(dd[k]-n*(dd[k]@n)[:,None]*rg.uniform(.80,1,(k.sum(),1))); X=((np.arctan2(dd[:,0],dd[:,1])/(2*np.pi)+.5)*w); Y=(.5-np.arcsin(dd[:,2])/np.pi)*h; m=.10*rg.random(N)**-.62; m=np.minimum(m,9); T_=np.stack([1+.35*rg.normal(0,1,N)*.6,np.ones(N),1-.35*rg.normal(0,1,N)*.6],1).clip(.5,1.6)
    for x,y,b,c in zip(X,Y,m,T_):
        r=2 if b<1.2 else 4; xi,yi=int(x),int(y)
        if yi<r+1 or yi>h-r-2 or xi<r+1 or xi>w-r-2: continue
        gy,gx=np.mgrid[-r:r+1,-r:r+1]; g=np.exp(-((gx+xi-x)**2+(gy+yi-y)**2)/(.55+.16*b)); im[yi-r:yi+r+1,xi-r:xi+r+1]+=(g[...,None]*c*b*1.1).astype(np.float32)
    cv2.imwrite(p,im[...,::-1])
wd,wt=envimg(p,1.15,-math.pi/2); BGN=wd.node_tree.nodes['Background']; W=water('湖',(.002,.008,.016),.015,.10,.05,.21,flow=(.02,.02),frames=(F0-1,F1+1),dist=.05); wp=mesh('湖',[(-4000,-400,0),(4000,-400,0),(4000,6000,0),(-4000,6000,0)],[(0,1,2,3)],W)
hm,ht=mat('远山'); ht.set(ht.b,'Base Color',(.006,.010,.018)); ht.set(ht.b,'Roughness',1.); X=np.linspace(-900,900,500); Y=np.linspace(380,900,60); grid(X,Y,lambda x,y:-4+62*ss(380,640,y)*ridged(x*.0035,y*.0035+3,6)+16*fbm(x*.03,y*.03,4)*ss(380,430,y)+30*ss(150,520,np.abs(x))*ss(380,430,y),hm,'远山')
# 灯塔
rk=pbr('石','rock',.4,1.,.12,.8,moss=.5); wl=pbr('塔白','rock',.35,.3,.05,.6,tint=(1.7,1.65,1.6)); rd,rt=mat('塔红'); rt.set(rt.b,'Base Color',(.35,.04,.025)); gm=emis('灯',(1.,.80,.46),260.); LX,LY=21.,64.; mb=MB(); z=np.linspace(-1,13.4,9); tube(mb,np.stack([z*0+LX,z*0+LY,z],1),np.linspace(2.5,1.55,9),28); 
for a_,b_ in((4.,5.6),(8.6,10.)): z=np.linspace(a_,b_,4); rr=2.5-(z+1)/14.4*.95+.02; tube(mb,np.stack([z*0+LX,z*0+LY,z],1),rr,28,mi=1)
tube(mb,np.array([(LX,LY,q) for q in(13.4,13.45,13.75,13.8)]),np.array([1.6,2.25,2.25,1.2]),28); tube(mb,np.array([(LX,LY,q) for q in(15.5,15.55,16.6,17.0)]),np.array([.8,1.55,.35,.04]),28,mi=1)
for k in range(8): a_=k*.785; tube(mb,np.array([(LX+1.2*math.cos(a_),LY+1.2*math.sin(a_),q) for q in(13.7,14.6,15.55)]),np.full(3,.05),6)
mb.obj('灯塔',[wl,rd]); r=rock(4,rk,5,.5,.5,link=True); r.location=(LX,LY,-.6); r.scale=(7.5,6,4.2); mb=MB(); tube(mb,np.array([(LX,LY,q) for q in(13.95,14.2,14.9,15.2)]),np.array([.2,.55,.55,.2]),16); mb.obj('灯',[gm])
L=bpy.data.lights.new('灯','SPOT'); L.energy=9e4; L.spot_size=.16; L.color=(1,.82,.52); L.shadow_soft_size=.3; Lo=bpy.data.objects.new('灯',L); s.collection.objects.link(Lo); Lo.location=(LX,LY,14.6); PL=bpy.data.lights.new('点','POINT'); PL.energy=900; PL.color=(1,.75,.4); q=bpy.data.objects.new('点',PL); s.collection.objects.link(q); q.location=(LX-2.4,LY-2.4,14.6)
bm,bt=mat('光束'); g=bt.n('ShaderNodeSeparateXYZ',{0:bt.n('ShaderNodeTexCoord').outputs['Object']}); fr_=bt.n('ShaderNodeLayerWeight',{0:.35}).outputs['Facing']; k=bt.math('MULTIPLY',bt.math('POWER',bt.math('SUBTRACT',1.,fr_),2.2),bt.math('DIVIDE',2.4,bt.math('ADD',g.outputs[1],6.))); bt.set(bt.out,0,bt.n('ShaderNodeAddShader',{0:bt.n('ShaderNodeBsdfTransparent'),1:bt.n('ShaderNodeEmission',{0:(1.,.80,.48),1:k})})); mb=MB(); tube(mb,np.array([(0,q,0) for q in np.linspace(.5,150,20)]),np.linspace(.45,10.,20),40); BM=mb.obj('光束',[bm]); BM.location=(LX,LY,14.6); BM.visible_shadow=False; BM.visible_diffuse=False
# 水母
def jelly(seed,col):
    g=np.random.default_rng(seed); m,t=mat('水母'); fc=t.n('ShaderNodeLayerWeight',{0:.42}).outputs['Facing']; z_=t.n('ShaderNodeSeparateXYZ',{0:t.n('ShaderNodeTexCoord').outputs['Object']}).outputs[2]; e=t.math('MULTIPLY_ADD',t.math('POWER',fc,1.7),3.4,.22); mx=t.n('ShaderNodeMixShader',{0:t.math('MULTIPLY_ADD',fc,.60,.10),1:t.n('ShaderNodeBsdfTransparent',{0:(.92,.96,1.)}),2:t.n('ShaderNodeEmission',{0:t.mix(t.rng(z_,-.3,.6),col[1],col[0]),1:e})}); t.set(t.out,0,mx); mb=MB(); n=26; ph=np.linspace(.02,1.72,18); a=np.linspace(0,2*np.pi,49); R=np.sin(ph)**.9*(1-.14*(ph>1.45)*(ph-1.45)/.27); Z=np.cos(ph)*.82
    P,A_=np.meshgrid(ph,a,indexing='ij'); rr=R[:,None]*(1+.035*np.cos(A_*8)*(P/1.7)**3); V=np.stack([rr*np.cos(A_),rr*np.sin(A_),Z[:,None]+.05*np.cos(A_*16)*(P/1.72)**8],-1); i=np.arange(V.shape[0]*49).reshape(-1,49); mb.add(V.reshape(-1,3),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4))
    for k in range(22): a_=k*.2856; t_=np.linspace(0,1,16)[:,None]; l=g.uniform(1.6,3.6); tube(mb,np.array((math.cos(a_)*.9,math.sin(a_)*.9,-.08))+np.concatenate([np.cos(a_)*(-.25*t_)+.12*np.sin(t_*7+k),np.sin(a_)*(-.25*t_)+.12*np.cos(t_*6+k*2),-l*t_],1),np.linspace(.008,.002,16),5)
    for k in range(5): a_=k*1.257; t_=np.linspace(0,1,20)[:,None]; l=g.uniform(1.6,2.4); tube(mb,np.array((math.cos(a_)*.22,math.sin(a_)*.22,.2))+np.concatenate([.16*np.sin(t_*11+k*2)*t_,.16*np.cos(t_*9+k)*t_,-l*t_],1),(.10*(1-t_[:,0])**.6+.010)*(1+.35*np.sin(t_[:,0]*60)),8)
    return mb.obj('水母',[m])
CO=[((.25,.85,1.),(.55,.35,1.)),((.95,.45,.85),(.35,.55,1.)),((.35,1.,.85),(.15,.45,1.)),((1.,.75,.45),(.95,.35,.6))]; J=[]
for k,(x,y,sz,z0,v,t0) in enumerate([(-1.75,5.2,.40,.3,.75,10.9),(1.9,8.2,.55,-.4,.95,11.1),(-4.6,12.5,.85,-.2,.8,11.1),(4.6,17,.8,-.6,1.,11.2),(-.4,17,.62,-.9,1.2,11.35),(-9.5,23,1.2,.3,.8,11.0),(8.4,28,1.0,.1,1.,11.1),(1.8,31,1.1,-.8,1.3,11.5),(-5.2,36,1.2,.6,.9,11.2),(14,44,1.3,1.,.9,11.),(-15,46,1.6,1.6,.8,11.),(-9,60,1.5,2.,1.,11.2),(5,66,1.5,1.,1.2,11.4),(-26,70,1.9,3.,.8,11)]): J.append((jelly(k,CO[k%4]),x,y,sz,z0,v,t0,rg.random()*6))
mt=dust('萤',np.stack([rg.uniform(-16,16,150),rg.uniform(4,46,150),rg.random(150)**2*4+.12],1),rg.uniform(.005,.011,150),26,(.65,.95,1.))
# 水下气泡
gm2,g2=mat('泡'); g2.set(g2.b,'Transmission Weight',1.); g2.set(g2.b,'IOR',.76); g2.set(g2.b,'Roughness',0.); import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=3,radius=1); me=bpy.data.meshes.new('泡'); b.to_mesh(me); b.free(); me.shade_smooth(); me.materials.append(gm2); bo=bpy.data.objects.new('泡',me); n=520; bp=scatter('泡',[bo],np.stack([rg.normal(0,.9,n),rg.uniform(-3.4,-.2,n),rg.uniform(-3.4,-.06,n)],1),S=.006+.045*rg.random(n)**3)[0]
UW=264 # 出水的那一帧
UNDER=os.environ.get('UNDER')=='1' # 只渲水下（10.33–11.4 秒），镜头不冒头
US=lambda f:10.29+(f-233)*.75/24.; 
if UNDER: F0,F1=231,262; UW=9999 # 12-28：水下多停一会儿，帧号改用成片帧号
LV=light_leaf(5.,.16)
def tick(t,f):
    for o,x,y,sz,z0,v,t0,ph in J:
        d=t-10.9; pu=math.sin(t*3.6+ph); key(o,f,location=(x+.12*math.sin(t+ph),y,z0+v*d+.10*sz*math.sin(t*3.6+ph-.9)),scale=(sz*(1-.13*pu),sz*(1-.13*pu),sz*(1+.12*pu)),rotation_euler=(.14*math.sin(t*.9+ph),.14*math.cos(t*.8+ph),t*.15+ph))
    key(bp,f,location=(0,0,1.5*(t-10.6))); hide=f>=UW; bp.hide_render=hide; bp.keyframe_insert('hide_render',frame=f); wp.hide_render=not hide; wp.keyframe_insert('hide_render',frame=f)
    BGN.inputs[1].default_value=1.15 if f>=UW else .0; BGN.inputs[1].keyframe_insert('default_value',frame=f)
    ang=float(-2.55+2.98*((t-11.)/2.42)**1.15 if t>11 else -2.55); az=math.atan2(-LX,-LY)+ang-.43; dr=(math.sin(az),math.cos(az),-.055); key(BM,f,rotation_euler=(math.asin(-.055)*1.,0,-az)); Lo.rotation_mode='XYZ'; key(Lo,f,rotation_euler=(math.pi/2-.055,0,-az))
    key(LV,f,location=(.2+.5*math.sin(t*2.2),-1.+2.9*(t-11.)+3.2,.75+.75*float(ss(11.,11.8,t))+.12*math.sin(t*4)) if f>=UW else (.10+.42*math.sin(t*5.2+.6),-3.9+.55*(t-10.3)+2.0+.25*math.sin(t*4),-1.9+2.1*(t-10.3)+.85+.10*math.sin(t*7)) if UNDER else (0,-50,0),rotation_euler=(.6+.5*math.sin(t*3),.7*math.sin(t*2.7),t*2.))
    if UNDER: q=(t-10.3); return dict(p=(.05*math.sin(t*5),-3.9+.55*q,-1.95+.35*q+1.05*q*q),l=(.12*math.sin(t*3),-1.6+.5*q,-.55+1.6*q),fov=62.,roll=.07*math.sin(t*3.))
    p=path([(10.5,(0,-3.6,-1.9)),(10.8,(0,-3.0,-1.1)),(11.02,(0,-2.3,.28)),(11.4,(0,-.9,.95)),(12.2,(.1,1.7,1.05)),(13.5,(.3,5.6,1.35))],t); l=path([(10.5,(0,-1,.6)),(10.9,(0,2,3.2)),(11.2,(0,12,5.5)),(11.8,(.4,30,6.4)),(13.5,(3.2,40,6.0))],t); return dict(p=p,l=l,fov=62.,roll=.05*math.sin(t*2.2))
def fx(im,f):
    t=f/24.; h,w=im.shape[:2]
    if f<UW: # 水下：蓝绿的光、从水面漏下来的光柱
        Y,X=np.mgrid[0:h,0:w].astype(np.float32); X=X/w-.5; Y=Y/h; r=np.arctan2(X,Y+.55); ry=(fbm(r*22+t*1.6,np.full_like(r,t*.8),3)**2.6*2.6)*np.exp(-Y*1.7); k=np.exp(-Y*1.5); base=np.stack([.004+.02*k,.05+.24*k,.09+.30*k],-1)*.8; lum=im.mean(-1,keepdims=True); gd=np.clip(im[...,:1]-im[...,2:3]*1.05,0,6); lum=np.clip(lum-gd*.6,0,None); up=float(ss(10.72,11.10,t)); sh=(fbm(X*7+t*1.3+.6*fbm(X*4,Y*6+t,2),Y*13-t*2.0,4)**3.*3.4)*np.exp(-Y*(4.2-2.6*up)); base=base*(1+.9*up)+sh[...,None]*np.array((.20,.55,.58))*(.35+.75*up)+gd*np.array((1.25,.78,.30))+cv2.GaussianBlur(gd.astype(np.float32),(0,0),w/60)[...,None]*np.array((1.,.62,.20))*1.4; return (base+ry[...,None]*np.array((.14,.55,.60))*.62+lum*np.array((.8,1.6,1.8))*2.4).astype(np.float32)
    if t>12.98: Y,X=np.mgrid[0:h,0:w].astype(np.float32); d=np.hypot((X/w-.72)*1.78,Y/h-.38); im=im+(np.exp(-d*d*26)*float(ss(13.0,13.35,t))*2.0)[...,None]*np.array((1.,.86,.62),np.float32) # 灯正对镜头，只在灯周围亮
    return im.astype(np.float32)
    fl=float(ss(13.02,13.40,t))**2.2; Y,X=np.mgrid[0:h,0:w].astype(np.float32); d=np.hypot((X/w-.62)*1.78,Y/h-.40); im=im+(np.exp(-d*d*(9*(1-fl)+.12))*fl*7)[...,None]*np.array((1.,.88,.66),np.float32)
    if f<UW+4: im=im+np.array((.7,.9,1.),np.float32)*max(0,1-(f-UW)/4.)*.13
    if t<11.3: q=math.exp(-(t-11.)*7); im=im*(1+.4*q)+np.array((.05,.10,.12),np.float32)*q # 镜头上的水
    return im
if UNDER: # 水下只留金叶和气泡
    for o_ in list(s.collection.all_objects):
        if o_.type in('MESH','LIGHT') and o_ not in(LV,bp) and o_.name!=LV.name: o_.hide_render=True
go('uw2' if UNDER else 'night',F0,F1,(lambda t,f:tick(US(f),f)) if UNDER else tick,cam,lambda f:dict(fx=lambda im:fx(im,US(f)*24. if UNDER else f),ev=.75 if f>=UW else 0.,bl=.20,vig=.3,sat=1.2,th=.7),blur=.4,cuts=(UW-1,))
