# 三 星湖点灯：夜里的湖、红白灯塔、码头挂灯、小船、紫树、星星路
lx,ly=-1.2,-1.2; lake=lambda x,y:(np.hypot((x-lx)*.92,y-ly)<6.3)|((np.abs(x-1.2)<1.6)&(y<-3))
H=isle(12,10,lambda x,y,z:z+1.3+1.8*ss(4,8,y+x*.35)-3.*np.maximum(1-ss(5.2,6.5,np.hypot((x-lx)*.92,y-ly)),(1-ss(1.1,1.7,np.abs(x-1.2)))*(y<-3))); nl=(wh,vi,yl); gN=leafmat('夜草',(.02,.12,.07),(.10,.34,.20),.4)
cover(H,lake,nl,1.,gN,220); a=np.linspace(0,2*np.pi,97)[:-1]; W_=water('湖水',(.008,.11,.34)); V=np.concatenate([[(lx,ly,.95)],np.stack([lx+7.4*np.cos(a),ly+6.9*np.sin(a),a*0+.95],1)]); mesh('湖',V,np.array([[0,1+i,1+(i+1)%96] for i in range(96)]),W_)
rx,ry=3.9,2.3; put(rock(4,STN,6,.5,.6,link=True),rx,ry,.9,0,(3.0,2.7,2.1)); zb=2.0
z=np.linspace(0,8.6,24); R=lambda q:1.55-q/8.6*.62; WH=flat('塔白',(.95,.93,.90),.5)
def ring(a0,a1,m,ex=0.): lathe([(R(a0)+ex,a0),(R((a0+a1)/2)+ex,(a0+a1)/2),(R(a1)+ex,a1)],m,(rx,ry,zb),36)
for i in range(6): ring(8.6*i/6,8.6*(i+1)/6,RED if i%2 else WH)
lathe([(.9,8.5),(1.45,8.6),(1.45,8.85),(.9,8.9)],RED,(rx,ry,zb),36); lathe([(.72,8.9),(.72,10.1)],emis('塔灯',(1.,.78,.40),9.),(rx,ry,zb),24); lathe([(1.12,10.05),(1.0,10.4),(.5,11.),(.12,11.35),(.10,11.7),(.001,11.75)],RED,(rx,ry,zb),32)
for j in range(8): b=j*math.pi/4; pole([(rx+1.38*math.cos(b),ry+1.38*math.sin(b),zb+8.8),(rx+1.38*math.cos(b),ry+1.38*math.sin(b),zb+9.4)],.04,wood2,6); pole([(rx+.78*math.cos(b),ry+.78*math.sin(b),zb+8.9),(rx+.78*math.cos(b),ry+.78*math.sin(b),zb+10.1)],.05,wood2,6)
for b,q in((-1.75,3.2),(-1.2,5.6),(-1.9,7.4)): box('塔窗',(rx+(R(q)+.0)*math.cos(b),ry+(R(q)+.0)*math.sin(b),zb+q),(.46,.16,.70),GOLD,b+math.pi/2)
box('塔门',(rx+R(.9)*math.cos(-1.55),ry+R(.9)*math.sin(-1.55),zb+.85),(.95,.24,1.7),wood,-1.55+math.pi/2); lamp((rx,ry-2.6,zb+2.4),420); lamp((rx-1.2,ry-1.4,zb+9.6),1500,(1,.74,.40),.4)
# 光束
bm,bt=mat('光束'); tc=bt.n('ShaderNodeSeparateXYZ',{0:bt.n('ShaderNodeTexCoord').outputs['Generated']}); e_=bt.n('ShaderNodeEmission',{0:(1.,.86,.52),1:1.5}); tr=bt.n('ShaderNodeBsdfTransparent'); lw=bt.n('ShaderNodeLayerWeight',{0:.5}).outputs['Facing']; fac=bt.math('MULTIPLY',bt.math('POWER',bt.math('SUBTRACT',1.,tc.outputs[2]),1.6),bt.math('MULTIPLY',bt.math('SUBTRACT',1.,lw),.42)); mx=bt.n('ShaderNodeMixShader',{0:fac,1:tr,2:e_}); bt.set(bt.out,0,mx)
o=lathe([(.35,0),(1.9,11.5)],bm,(rx-.6,ry-.2,zb+9.5),40); o.rotation_euler=(0,-math.pi/2+.16,-.10); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
# 码头
zd=1.75; px=lambda q:-6.6+3.6*q; py=lambda q:-7.2+5.2*q
for i in range(13): q=(i+.5)/13; box('码头板',(px(q),py(q),zd),(2.3,.42,.14),wood,math.atan2(5.2,3.6)-math.pi/2)
nx,ny=5.2/6.32,-3.6/6.32; L=[]
for q in(.12,.55,.98):
    for sg in(-1,1): x,y=px(q)+sg*nx*1.1,py(q)+sg*ny*1.1; pole([(x,y,.2),(x,y,zd+(2.5 if sg>0 or q>.9 else 1.0))],.12,wood2); (box('码头灯',(x,y,zd+2.75),(.42,.42,.56),GOLD),box('灯帽',(x,y,zd+3.08),(.62,.62,.12),wood2),lamp((x,y-.5,zd+2.7),130),L.append((x,y,zd+2.4))) if sg>0 or q>.9 else None
flags(L[0],L[1],6,.3); flags(L[1],L[3] if len(L)>3 else L[2],6,.3)
# 船
def boat(x,y,rz,sc=1.):
    e=empty(x,y,.98,rz,sc); u=np.linspace(-1,1,15); v=np.linspace(0,np.pi,11); U,Vv=np.meshgrid(u,v,indexing='ij'); wd=.85*(1-U**2)**.5; V=np.stack([U*1.75,np.cos(Vv)*wd,-np.sin(Vv)*.62*(1-U**4*.5)+.36*U**2+.5],-1).reshape(-1,3); i=np.arange(len(V)).reshape(15,11); o=mesh('船',V,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),RED); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.10; o.parent=e; box('坐板',(0,0,.42),(.4,1.5,.08),wood,par=e); pole([(1.45,0,.6),(1.45,0,2.0)],.05,wood2,par=e); box('船灯',(1.45,0,2.1),(.34,.34,.44),GOLD,par=e); return e
boat(-.3,-4.4,.25,1.15); lamp((1.3,-4.7,3.1),160); child('jiaxun','call_signal_raise',.6,-.55,-4.4,1.25,.1,2.0); child('jiashuo','idle',.3,.55,-4.15,1.25,-.25,2.0); child('hanhan','cheer',.5,px(.80),py(.80),zd+.08,-.35)
# 星星路：湖面上一条弯弯的星光
sb=emis('星光',(.62,.80,1.),9.); sy_=emis('星黄',(1.,.86,.42),9.); n=230; u=rg.random(n); x=-4.4+6.2*u+rg.normal(0,.42,n); y=2.9-2.6*np.sin(u*2.9)+rg.normal(0,.42,n); S=[mesh('星',np.array([[(.32 if k%2==0 else .10)*math.cos(k*math.pi/4),(.32 if k%2==0 else .10)*math.sin(k*math.pi/4),0] for k in range(8)]+[[0,0,0]]),np.array([[8,k,(k+1)%8] for k in range(8)]),m,link=False) for m in(sb,sy_)]; proto(S) if False else None
scatter('星路',S,np.stack([x,y,x*0+1.04],1),np.stack([x*0,x*0,rg.random(n)*6],1),rg.uniform(.25,1.0,n)); gl=lamp((-1.4,.9,2.0),260,(.45,.62,1.),1.5)
n=60; a=rg.random(n)*6.28; r=rg.uniform(2,9.6,n); scatter('萤',[rock(61,emis('萤火',(.80,1.,.40),10.),2,.1,1.)],np.stack([r*np.cos(a),r*np.sin(a),rg.uniform(2.2,7.,n)],1),None,rg.uniform(.05,.09,n))
NT_=[leafmat('夜叶',(.012,.13,.10),(.07,.34,.22),.4),leafmat('夜叶蓝',(.012,.10,.15),(.06,.26,.34),.4),leafmat('紫叶',(.28,.10,.55),(.62,.36,.92),.5,tcol=(1.3,1.1,1.5))]; TR=[tree(k,NT_[k],[6.6,7.2,6.0][k],[2.9,3.1,2.8][k]) for k in range(3)]; NC=leafmat('夜针',(.010,.09,.09),(.05,.24,.20),.35); CF=[conifer(k,bark,NC,H=9,R=.24,L0=2.6) for k in range(2)]
plant('树',TR,[-8.2,-5.8,-2.4,8.4,-8.8,7.6],[2.4,6.0,7.6,4.4,-1.8,-3.6],[1.,1.05,1.1,.9,.62,.85],H,[2,0,1,0,1,2]); plant('松',CF,[-7.6,-4.2,.4,2.6,6.4,8.8],[4.8,7.8,8.6,7.6,6.6,1.4],[.9,1.05,1.1,1.0,1.05,.7],H)
BU=[bush(1,NT_[0]),bush(2,NT_[0],vi),bush(3,NT_[1],wh)]; plant('丛',BU,[-9.2,-8.6,5.6,7.2,8.8,3.2,.6,-3.2],[.4,-4.2,-5.4,-1.2,1.4,-7.6,-8.4,-8.6],[1.,1.,1.1,1.2,.9,.9,.8,.8],H); put(rock(9,STN,5,.4,.8,link=True),5.2,-3.6,float(H(5.6,-3.6)[0]),1,1.1); put(rock(8,STN,5,.4,.8,link=True),-7.6,.6,float(H(-7.9,.6)[0]),1,.9)
for x,y in((7.2,-2.4),(-8.4,-3.4)): lantern(x,y,float(H(x,y)[0]),2.4,150)
ribbon([1.2]*12,np.linspace(-10.2,-6,12),[.93]*12,[1.35]*12,W_); sheet(1.2,-10.1,.9,2.7,7,2.); EV=.55; CAM=((-2.,-34,14.),(0,0,3.6),43.)
