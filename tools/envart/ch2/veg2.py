#!/usr/bin/env python3
"""第二章自己的植物、动物模型和叶片图集（不动公用的 veg.py / tiles.py）。先跑公用的 tiles.py、rocks_hi.py、veg.py。
输出 own_models.bin（同名的盖掉公用模型，新名字在 ch2_world.ts 的 lod 里登记）和 leaf2.png（在公用 leaf.png 上换掉针叶、樱花、蕨叶，空位画动物毛色）。"""
import numpy as np, cv2, json, os, struct, sys
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/w')
exec(open(D+'/../veg.py').read().split("RS=[(1,")[0])   # 借用建模函数
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# ================= 叶片图集 =================
A=2048; CLP=512; _im=cv2.imread(OUT+'/leaf.png',-1).astype(np.float32)/255; im=_im[...,2::-1].copy(); al=_im[...,3].copy(); SH=4; F=16
hexc=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255
def clear(x0,y0,w,h): al[y0:y0+h,x0:x0+w]=0
def poly(P,col,a=1.):
  P=np.asarray(P,float); x0,y0=np.maximum(np.floor(P.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(P.max(0)).astype(int)+2,A)
  if x1<=x0 or y1<=y0: return
  m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[np.round((P-[x0,y0])*F).astype(np.int32)],255,cv2.LINE_AA,SH); m=m.astype(np.float32)/255*a; k=m[...,None]; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-k)+k*np.asarray(col,np.float32); al[y0:y1,x0:x1]=np.maximum(al[y0:y1,x0:x1],m)
def ell(x,y,rx,ry,a,col,al_=1.,n=14): t=np.arange(n)*6.2832/n; c,s=np.cos(a),np.sin(a); u,v=rx*np.cos(t),ry*np.sin(t); poly(np.stack([x+u*c-v*s,y+u*s+v*c],1),col,al_)
def inside(P,x0,y0,m=5): P=np.asarray(P); return P[...,0].min()>x0+m and P[...,0].max()<x0+CLP-m and P[...,1].min()>y0+m and P[...,1].max()<y0+CLP-m
# —— 针叶：一枝松枝，根在左、尖在右；小枝一根根分开，枝尖嫩绿
r=np.random.default_rng(70); ox,oy=3*CLP,0; clear(ox,oy,CLP,CLP); tw=[]
stem=lambda t:(ox+14+t*470,oy+256+10*np.sin(t*3.))
for k in range(12):
  t=.03+.90*k/11
  for sg in(-1,1): x,y=stem(t+.02*(sg>0)); tw.append((x,y,sg*(1.02-.42*t)+r.normal(0,.06),(226*(1-t)**.62+34)*(.72 if k==0 else 1)*r.uniform(.88,1.08),sg))
x,y=stem(.93); tw.append((x,y,0,44,1)); poly([(ox+6,oy+249),(ox+470,oy+257),(ox+470,oy+260),(ox+6,oy+264)],hexc('#4b3a2b'))
for pas in range(3):
  for x,y,a,l,sg in tw:
    n_=int(l/3.4); crv=-sg*.30
    for k in range(n_):
      s_=(k+.5)/n_; aa=a+crv*s_; bx=x+l*(np.sin(a+crv*s_)-np.sin(a))/crv if abs(crv)>1e-3 else x+np.cos(a)*l*s_; by=y-l*(np.cos(a+crv*s_)-np.cos(a))/crv if abs(crv)>1e-3 else y+np.sin(a)*l*s_
      if pas==0:
        if k%3==0: ell(bx,by,9,8*(1.1-.5*s_),aa,hexc('#1f4733'),1)
        continue
      for q in(-1,1):
        if pas==2 and r.random()<.45: continue
        na=aa+q*r.uniform(.42,.80); nl=r.uniform(15,23)*(1.08-.35*s_)*(1 if pas==1 else .85); c=(hexc('#2f6a47') if pas==1 else hexc('#5f9d58'))*r.uniform(.86,1.12); c=c*(1-.55*s_)+(hexc('#86bb5e') if pas==2 else hexc('#4c8a4d'))*.55*s_; w=1.9; p=[(bx+np.sin(na)*w,by-np.cos(na)*w),(bx-np.sin(na)*w,by+np.cos(na)*w),(bx+np.cos(na)*nl,by+np.sin(na)*nl)]
        if inside(p,ox,oy): poly(p,c)
# —— 樱花：一簇簇小花堆成的云，边缘散、有透光孔，不描边
r=np.random.default_rng(71); ox,oy=2*CLP,3*CLP; clear(ox,oy,CLP,CLP); cl=[]
for k in range(15): a=k*2.4+r.uniform(-.3,.3); q=np.sqrt((k+.3)/15)*158; cl.append((ox+256+np.cos(a)*q,oy+256+np.sin(a)*q*.90,r.uniform(44,66)*(1.12-.35*q/158)))
def blo(x,y,s,c,rot): 
  for k in range(5): a=rot+k*1.2566; ell(x+np.cos(a)*s*.52,y+np.sin(a)*s*.52,s*.54,s*.40,a,c*(1.03 if k%2 else .97),1,9)
for x,y,q in cl: ell(x,y,q*.86,q*.80,0,hexc('#e88fb2'),1,20)
for pas in range(3):
  for x,y,q in sorted(cl,key=lambda c:c[1]+r.normal(0,30),reverse=True):
    for k in range((16,17,13)[pas]):
      a=r.random()*6.283; d=q*np.sqrt(r.random())*(1.12,1.0,.80)[pas]; px,py=x+np.cos(a)*d,y+np.sin(a)*d-(0,3,q*.20)[pas]; s=r.uniform(8.5,13.5); up=np.clip(.5-(py-y)/q*.5-(py-oy-256)/900,0,1)
      c=[hexc('#e58bb0'),hexc('#f6adc8'),hexc('#ffd3e0')][pas]*(1-up*.35)+[hexc('#f3a5c3'),hexc('#ffc7d9'),hexc('#fff0f3')][pas]*up*.35
      if inside([(px-s*1.2,py-s*1.2),(px+s*1.2,py+s*1.2)],ox,oy): blo(px,py,s,c,r.random()*6)
      if pas==2 and k%5==0: ell(px,py,2.4,2.4,0,hexc('#f2b04e'))
for k in range(46):   # 边上散开的单朵
  a=r.random()*6.283; d=r.uniform(196,236); px,py=ox+256+np.cos(a)*d,oy+256+np.sin(a)*d*.92; s=r.uniform(7,10)
  if inside([(px-s*1.2,py-s*1.2),(px+s*1.2,py+s*1.2)],ox,oy): blo(px,py,s,hexc(['#f6adc8','#ffd3e0','#ffc0d6'][k%3]),r.random()*6)
# —— 蕨叶：一片片分开的羽状小叶，根在下、尖在上
r=np.random.default_rng(72); ox,oy=2*CLP,CLP; clear(ox,oy,CLP,CLP)
for k in range(14):
  t=k/14; y=oy+500-t*474; hw=(168*np.sin(np.pi*min(1,t*.86+.16))**.75)*(1-t*.30)+8
  for sg in(-1,1):
    a=-np.pi/2+sg*(1.28-.42*t); L=hw; c=hexc(['#5b9446','#6aa34e','#4f8640'][k%3])*(.80+.34*t); s_=np.linspace(0,1,13); cv=-sg*.42; px=ox+256+np.cumsum(np.r_[0,np.cos(a+cv*s_[1:])])*L/12; py=y+np.cumsum(np.r_[0,np.sin(a+cv*s_[1:])])*L/12; nx,ny=-np.sin(a+cv*s_),np.cos(a+cv*s_); w=(15.*(1-t*.45))*np.sin(np.pi*np.clip(s_*.80+.18,0,1))**.7*(1+.22*(np.arange(13)%2)); w[-1]=.5
    poly(np.concatenate([np.stack([px+nx*w,py+ny*w],1),np.stack([px,py],1)[::-1]]),c*1.05); poly(np.concatenate([np.stack([px-nx*w,py-ny*w],1),np.stack([px,py],1)[::-1]]),c*.95)
poly([(ox+252,oy+510),(ox+260,oy+510),(ox+258,oy+20),(ox+254,oy+20)],hexc('#7f9450'))
# —— 木板：四块手绘木板（顺着木纹流动的长线、节疤、磨亮的边），代替原来条形码一样的细纹
r=np.random.default_rng(73); ox,oy=CLP,3*CLP; yy_,xx_=np.mgrid[0:512,0:128].astype(np.float32)
def wn(sx,sy,seed,o=3):
  q=np.random.default_rng(seed); a=np.zeros((512,128),np.float32); g=1.; s=0
  for k in range(o): m=q.random((max(3,int(512/sy*2**k))+2,max(3,int(128/sx*2**k))+2)).astype(np.float32); a+=g*cv2.resize(m,(128,512),interpolation=cv2.INTER_CUBIC); s+=g; g*=.5
  return a/s
for k in range(4):
  base=hexc(['#8a5c39','#99693f','#79502f','#a37348'][k]); kn=[(r.uniform(30,98),r.uniform(60,450),r.uniform(7,12)) for _ in range([1,2,1,1][k])]; wx=xx_+16*(wn(90,260,k+1,2)-.5)
  for x,y,q in kn: d2=((xx_-x)/2.0)**2+((yy_-y)/5.2)**2; wx=wx+(xx_-x)*1.5*np.exp(-d2/(q*q*.8))   # 木纹绕着节疤走
  ph=wx/13.+.8*wn(60,300,k+9,2); g1=np.abs(((ph%1)+1)%1-.5)*2; ln=ss(.78,.97,g1)*(.35+.65*wn(40,120,k+20,2)); g2=np.abs(((ph*2.7+.3)%1)-.5)*2; tone=.90+.22*(wn(50,200,k+30,3)-.5)*2*.6
  c=base*np.ones((512,128,3),np.float32)*tone[...,None]; c*=(1-.30*ln-.08*ss(.8,1,g2))[...,None]
  for x,y,q in kn: d=np.hypot((xx_-x),(yy_-y)*.72)/q; c*=(1-.42*ss(1.15,.55,d)+.10*ss(.25,.0,np.abs(d-1.35)))[...,None]
  e=np.minimum(xx_,127-xx_)+2.5*(wn(20,26,k+40,2)-.5)*2; c=c*(1+.24*(ss(9,5,e)*ss(1.5,4.,e)))[...,None]; c*=(1-.62*ss(3.2,.6,e))[...,None]; c*=(1-.16*ss(40,0,np.minimum(yy_,511-yy_)))[...,None]
  im[oy:oy+512,ox+k*128:ox+k*128+128]=np.clip(c,0,1)
al[oy:oy+512,ox:ox+512]=1
# ================= 动物：一块雕出来的身体（距离场融合）+ 侧面投影的毛色 =================
CO=(1540,1798)   # 图集里的空位，512×186
import fast_simplification; from skimage.measure import marching_cubes
def smin(a,b,k): h=np.clip(k-np.abs(a-b),0,None)/k; return np.minimum(a,b)-h*h*k*.25
def E_(p,c,r_,rx=0,ry=0,rz=0):
  c=np.asarray(c,float); q=p-c; cx,sx,cy,sy,cz,sz=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry),np.cos(rz),np.sin(rz); M=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]); q=q@M; r_=np.asarray(r_,float); k0=np.linalg.norm(q/r_,axis=-1); k1=np.linalg.norm(q/r_**2,axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
def C_(p,a,b,ra,rb): a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; t=np.clip((p-a)@d/(d@d),0,1); return np.linalg.norm(p-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
mir=lambda p:np.concatenate([np.abs(p[...,:1]),p[...,1:]],-1)
def sculpt(f,box,h,tri,name,colf,rect,pose=None,W=0.,wh=(.0,1.)):
  """f(p) 距离场；colf(z,y,x) 毛色；rect=(x,y,w,h) 贴图格；pose(p) 最后摆姿势"""
  lo,hi=np.array(box[0],float),np.array(box[1],float); n=((hi-lo)/h).astype(int)+1; ax=[lo[k]+np.arange(n[k])*h for k in range(3)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1); G=np.stack([f(P[i]) for i in range(n[0])]); v,fc,_,_=marching_cubes(G.astype(np.float32),0.,spacing=(h,)*3); v=v+lo
  v2,f2=v.astype(np.float32),fc.astype(np.int32)
  for ag in(3,5,7): v2,f2=fast_simplification.simplify(v2,f2,target_count=tri,agg=ag) if len(f2)>tri*1.05 else (v2,f2)
  e=1.5e-3; g=np.stack([f(v2+np.eye(3)[k]*e)-f(v2-np.eye(3)[k]*e) for k in range(3)],-1); nn=nz(g); a,b,c=v2[f2[:,0]],v2[f2[:,1]],v2[f2[:,2]]; 
  if (np.cross(b-a,c-a)*nn[f2].mean(1)).sum()<0: f2=f2[:,::-1]
  X,Y,w,hh=rect; zz,yy=np.meshgrid(lo[2]+(np.arange(w)+.5)/w*(hi[2]-lo[2]),hi[1]-(np.arange(hh)+.5)/hh*(hi[1]-lo[1])); im[Y:Y+hh,X:X+w]=np.clip(colf(zz,yy),0,1); al[Y:Y+hh,X:X+w]=1
  uv=np.stack([(X+1+(v2[:,2]-lo[2])/(hi[2]-lo[2])*(w-2))/A,(Y+1+(hi[1]-v2[:,1])/(hi[1]-lo[1])*(hh-2))/A],1)
  occ=np.zeros(len(v2)); 
  for t in(.03,.07,.14): occ=np.maximum(occ,np.clip(1-f(v2+(nn+[0,-.35,0])*t)/(t*.9),0,1)*(1-t*2))
  ao=np.clip((.70+.34*np.clip(nn[:,1]*.6+.5,0,1))*(1-.55*occ),.25,1); wind=W*ss(wh[0],wh[1],v2[:,1])
  if pose is not None: v3=pose(v2); nn=nz(pose(v2+nn*1e-3)-v3); v2=v3
  print(name,len(f2),'tris'); return dict(p=v2.astype(float),n=nn,u=uv,c=np.stack([ao,wind,np.full(len(v2),.5),np.zeros(len(v2))],1),i=f2)
mixc=lambda a,b,t:np.asarray(a)*(1-t[...,None])+np.asarray(b)*t[...,None]
def join(*M):
  k=0;o=[]
  for m in M: o.append((m,k)); k+=len(m['p'])
  return dict(p=np.concatenate([m['p'] for m,_ in o]),n=np.concatenate([m['n'] for m,_ in o]),u=np.concatenate([m['u'] for m,_ in o]),c=np.concatenate([m['c'] for m,_ in o]),i=np.concatenate([m['i']+k for m,k in o]))
def eyes(b,c,q,nrm,wind=0): blob(b,c,q,9,wind=wind,sub=2,under=1.); 
def deer2(baby,rect):
  k=1.16 if baby else 1.; HZ,HY=.56,1.30   # 头的位置（没转头的时候）
  def f(p):
    q=mir(p); d=E_(p,[0,.80,-.20],[.150,.165,.24]); d=smin(d,E_(p,[0,.80,.10],[.145,.170,.23]),.16); d=smin(d,E_(p,[0,.86,.26],[.105,.150,.120],-.5),.12); d=smin(d,C_(p,[0,.92,.28],[0,1.20,.43],.098,.068),.12)   # 胸、背、颈
    h=E_(p,[0,HY,HZ-.02],[.088*k,.088*k,.110*k]); h=smin(h,C_(p,[0,HY-.030,HZ+.06],[0,HY-.055,HZ+.185],.052*k,.034),.06); d=smin(d,h,.07)   # 头、嘴
    d=smin(d,E_(q,[.150*k,HY+.105,HZ-.075],[.036,.105*k,.020],-.1,.35,-1.02),.022)   # 耳朵
    d=smin(d,E_(q,[.075,.74,-.27],[.070,.150,.110]),.08); d=smin(d,E_(q,[.070,.72,.20],[.055,.130,.075]),.07)   # 大腿、肩
    d=smin(d,C_(q,[.082,.64,-.28],[.080,.40,-.33],.052,.027),.04); d=smin(d,C_(q,[.080,.40,-.33],[.080,.07,-.285],.025,.018),.018); d=smin(d,C_(q,[.072,.64,.205],[.072,.36,.215],.043,.024),.04); d=smin(d,C_(q,[.072,.36,.215],[.072,.07,.200],.023,.018),.016)
    d=smin(d,E_(q,[.080,.035,-.275],[.026,.045,.034]),.012); d=smin(d,E_(q,[.072,.035,.210],[.026,.045,.034]),.012); d=smin(d,E_(p,[0,.86,-.445],[.040,.075,.042],-.5),.035); return d
  def col(z,y):
    c=np.ones(z.shape+(3,))*hexc('#c07c47'); c=mixc(c,hexc('#a3622f'),ss(.86,.97,y)*ss(.40,.2,z)); c=mixc(c,hexc('#f0dcb8'),ss(.735,.655,y+.10*np.abs(z))*ss(.55,.62,y)*ss(.36,.28,np.abs(z))); c=mixc(c,hexc('#f3e3c4'),ss(.10,.05,np.abs(z-(.375+.30*(y-.9))))*ss(.82,.88,y)*ss(1.19,1.12,y)*(z>.30)*.85)   # 肚皮、前胸
    c=mixc(c,hexc('#8f5b34'),ss(.42,.25,y)); c=mixc(c,hexc('#3f2f27'),ss(.095,.070,y)); hd=(y>HY-.14); c=np.where((hd&(z>HZ+.05))[...,None],mixc(c,hexc('#f0dcb8'),ss(HY-.03,HY-.055,y)*.9),c); c=mixc(c,hexc('#8a5330'),np.where(hd,ss(HY+.02,HY+.07,y)*ss(HZ-.06,HZ+.02,z)*.5,0)); c=mixc(c,hexc('#33261f'),np.where(hd,ss(HZ+.176,HZ+.192,z),0)); c=mixc(c,hexc('#f7ecd6'),ss(-.405,-.44,z)*ss(.78,.80,y)*1.)
    rg=np.random.default_rng(5)
    for q in range(26 if baby else 17): zz=-.36+.60*rg.random(); yy=.845+.105*rg.random()*(1-abs(zz+.08)*.6); c=mixc(c,hexc('#f7e6c6'),ss(.019,.011,np.hypot((z-zz)*.8,y-yy)))
    c=mixc(c,hexc('#e9b9a0'),ss(.030,.016,np.abs(y-HY-.110)+np.abs(z-HZ+.062)*1.2)*.9); return c
  a_=.42 if baby else .55; c_,s_=np.cos(a_),np.sin(a_)
  def pose(p):   # 头颈转向一边
    t=ss(.95,1.25,p[:,1])*ss(.15,.36,p[:,2]); x,z=p[:,0],p[:,2]-.36; a=a_*t; return np.stack([x*np.cos(a)+z*np.sin(a),p[:,1],-x*np.sin(a)+z*np.cos(a)+.36],1)
  m=sculpt(f,((-.34,-.03,-.54),(.34,1.52,.80)),.0125,2300 if not baby else 1900,'deer',col,rect,pose,W=.10,wh=(.95,1.5)); b=B(); R=lambda x,y,z:pose(np.array([[x,y,z]]))[0]
  for s in(-1,1):
    blob(b,R(s*.076*k,HY+.012,HZ+.040),[.017*k,.027*k,.024*k],9,ry=a_+s*.35,wind=.10,sub=1,under=1.); blob(b,R(s*.090*k,HY+.022,HZ+.052),.0065*k,7,sub=1,wind=.10,under=1.)
    if not baby: u9=sw(16); [tube(b,[R(*q) for q in P],R_,6,(*u9,*u9),wind=np.full(len(P),.10)) for P,R_ in(([(s*.040,HY+.075,HZ-.045),(s*.085,HY+.17,HZ-.095),(s*.130,HY+.27,HZ-.090),(s*.125,HY+.37,HZ-.045)],[.017,.014,.011,.004]),([(s*.092,HY+.185,HZ-.095),(s*.120,HY+.24,HZ-.02),(s*.115,HY+.29,HZ+.02)],[.012,.009,.003]),([(s*.128,HY+.27,HZ-.09),(s*.175,HY+.32,HZ-.12)],[.009,.003]))]
  return join(m,b.out())
def rabbit2(white,rect):
  def f(p):
    q=mir(p); d=E_(p,[0,.115,-.055],[.092,.105,.115]); d=smin(d,E_(p,[0,.125,.045],[.070,.088,.075]),.06); d=smin(d,E_(p,[0,.235,.105],[.064,.062,.072]),.045); d=smin(d,E_(p,[0,.215,.160],[.034,.028,.030]),.03); d=smin(d,E_(q,[.034,.360,.062],[.020,.088,.012],-.22,.25,-.16),.02)
    d=smin(d,E_(q,[.068,.060,-.055],[.036,.052,.072]),.03); d=smin(d,E_(q,[.062,.016,.005],[.020,.016,.058]),.018); d=smin(d,C_(q,[.036,.095,.085],[.034,.020,.110],.024,.017),.022); d=smin(d,E_(p,[0,.110,-.172],[.038,.038,.034]),.012); return d
  def col(z,y):
    a,b_=(hexc('#f3ece0'),hexc('#fffaf0')) if white else (hexc('#b98a5c'),hexc('#f2e2c6')); c=np.ones(z.shape+(3,))*a; c=mixc(c,b_,ss(.09,.05,y)*.9); c=mixc(c,b_,ss(.145,.165,z)*ss(.18,.2,y)*ss(.245,.225,y)); c=mixc(c,b_,ss(-.150,-.165,z)); c=mixc(c,hexc('#e6a9a2'),ss(.013,.006,np.abs(z-.069-(y-.36)*-.20))*ss(.29,.31,y)*ss(.445,.42,y)*.85); c=mixc(c,hexc('#d98b86'),ss(.180,.186,z)*ss(.21,.215,y)*ss(.236,.23,y)); return c*(1 if white else 1)
  m=sculpt(f,((-.13,-.01,-.23),(.13,.47,.21)),.0055,1150,'rabbit',col,rect,W=.10,wh=(.28,.46)); b=B()
  for s in(-1,1): blob(b,[s*.055,.246,.128],[.011,.017,.015],9,ry=s*.5,sub=1,under=1.); blob(b,[s*.0635,.253,.135],.0045,7,sub=0,under=1.)
  return join(m,b.out())
def squir2(rect):
  def f(p):
    q=mir(p); d=E_(p,[0,.090,-.01],[.058,.080,.062]); d=smin(d,E_(p,[0,.140,.012],[.042,.055,.044]),.04); d=smin(d,E_(p,[0,.218,.040],[.046,.043,.050]),.03); d=smin(d,E_(p,[0,.205,.085],[.020,.017,.018]),.018); d=smin(d,E_(q,[.030,.268,.020],[.012,.026,.010],-.1,0,-.2),.012); d=smin(d,E_(q,[.045,.045,.010],[.026,.040,.045]),.02); d=smin(d,E_(q,[.040,.012,.045],[.014,.011,.030]),.01); d=smin(d,C_(q,[.040,.155,.030],[.014,.135,.078],.016,.010),.012)
    for a,b_,ra,rb in(((0,.05,-.05),(0,.075,-.125),.022,.046),((0,.075,-.125),(0,.19,-.150),.046,.060),((0,.19,-.150),(0,.295,-.120),.060,.050),((0,.295,-.120),(0,.325,-.065),.050,.022)): d=smin(d,C_(p,a,b_,ra,rb),.03)
    return d
  def col(z,y): c=np.ones(z.shape+(3,))*hexc('#c0703a'); c=mixc(c,hexc('#f3dfc0'),ss(.030,.045,z)*ss(.19,.17,y)*ss(.03,.05,y)); c=mixc(c,hexc('#f3dfc0'),ss(.075,.09,z)*ss(.205,.195,y)*ss(.17,.18,y)); c=mixc(c,hexc('#8f4a22'),ss(-.06,-.10,z)*.55); c=mixc(c,hexc('#e39a5c'),ss(-.17,-.20,z)*.8); c=mixc(c,hexc('#3a2a22'),ss(.098,.101,z)*(y>.2)); return c
  m=sculpt(f,((-.09,-.005,-.23),(.09,.36,.12)),.0055,900,'squir',col,rect,W=.10,wh=(.2,.34)); b=B()
  for s in(-1,1): blob(b,[s*.036,.228,.066],[.007,.011,.010],9,ry=s*.5,sub=1,under=1.); blob(b,[s*.041,.233,.071],.003,7,sub=0,under=1.)
  blob(b,[0,.140,.092],[.016,.018,.016],2,sub=1); return join(m,b.out())
def bird(rect):
  """翠鸟：站在木桩上，嘴长、头大、尾短"""
  def f(p):
    q=mir(p); d=E_(p,[0,.105,-.005],[.056,.082,.066],-.45); d=smin(d,E_(p,[0,.205,.035],[.050,.050,.058]),.04); d=smin(d,C_(p,[0,.198,.08],[0,.186,.205],.017,.004),.014); d=smin(d,E_(q,[.046,.110,-.030],[.018,.068,.050],-.55,0,.12),.010); d=smin(d,C_(p,[0,.06,-.06],[0,.005,-.115],.026,.016),.03); d=smin(d,E_(p,[0,.250,-.005],[.016,.022,.036],.5),.02); d=smin(d,C_(q,[.018,.04,.01],[.020,.0,.018],.010,.009),.008); return d
  def col(z,y): c=np.ones(z.shape+(3,))*hexc('#2f93cf'); c=mixc(c,hexc('#ee9a4a'),ss(-.005,.025,z-(y-.10)*.1)*ss(.165,.150,y)*ss(.03,.05,y)); c=mixc(c,hexc('#fff3df'),ss(.030,.045,z)*ss(.180,.172,y)*ss(.150,.158,y)); c=mixc(c,hexc('#ee9a4a'),ss(.026,.016,np.hypot((z-.045)*.9,y-.196))); c=mixc(c,hexc('#2a2d33'),ss(.088,.096,z)); c=mixc(c,hexc('#1f6fae'),ss(.0,-.03,z)*ss(.17,.15,y)*.8); c=mixc(c,hexc('#e8743b'),ss(.016,.010,y)); return c
  m=sculpt(f,((-.08,-.01,-.15),(.08,.29,.22)),.005,900,'bird',col,rect); b=B()
  for s in(-1,1): blob(b,[s*.041,.214,.062],[.007,.010,.009],9,ry=s*.5,sub=1,under=1.); blob(b,[s*.046,.218,.066],.003,7,sub=0,under=1.)
  return join(m,b.out())
X_,Y_=CO; AN={'deer':deer2(False,(X_,Y_,150,184)),'fawn':deer2(True,(X_+152,Y_,150,184)),'rabbit':rabbit2(True,(X_+304,Y_,96,104)),'rabbit_b':rabbit2(False,(X_+402,Y_,96,104)),'squir':squir2((X_+304,Y_+106,96,78)),'bird':bird((X_+402,Y_+106,96,78))}
o=np.array([.05,1.75,.02]); b=B(); log(b,[0,0,0],[.05,1.75,.02],.10,.085,9,seg=3); log(b,[.30,.1,.16],[.33,1.25,.14],.075,.06,8); ring(b,[.045,1.45,.02],.098,.016,m=10); bd=AN.pop('bird'); bd['p']=bd['p']*1.12+o; AN['kfish']=join(b.out(),bd)
# ================= 树 =================
def pine2(seed,far=0,tall=1.,lean=0.):
  """针叶树：树干一直收到尖；每层两圈松枝，外圈枝尖往下垂，层与层之间露一点暗"""
  r=np.random.default_rng(seed); b=B(); H=9.8*tall; tp=lambda y:np.array([lean*(y/H)**2*1.2,y,lean*.5*np.sin(y/H*3)*.3])
  if far<2: tube(b,[tp(y)-[0,.35*(y==0),0] for y in((0,1.0,H*.35,H*.7,H*1.0) if not far else (0,H*.5,H*.98))],(.34,.25,.18,.09,.012) if not far else (.28,.14,.01),7 if not far else 4,BARK,ao=(.72,.62,.52,.52,.7) if not far else (.5,.3,.5),flare=.35 if not far else 0)
  W=[11,8,5][far]; u0,v0,u1,v1=PN; vm=(v0+v1)/2
  for w in range(W):
    t=w/(W-1); y=1.35+(H-1.75)*(t**.90); L=2.55*(1-t)**.86*(1+.10*np.sin(w*2.6+seed))+.34; a0=w*.9+r.random()*.5; sp=(H-1.4)/W
    rings=((1.0,.46,1.),(.70,.04,.82)) if not far else ((1.0,.10,1.),)
    for R1,R0,sh in rings:
      if R0>.3 and L<.75: R0=.05
      m=max(4,int(round(([15,9,6][far] if R1==1. else 8)*(L/2.9)**.62+2-far)))
      for k in range(m):
        a=a0+k*6.283/m+r.uniform(-.13,.13)+(.2 if R1<1 else 0); d=np.array([np.cos(a),0,np.sin(a)]); s=np.cross(d,[0,1,0]); l=L*r.uniform(.86,1.12); wd=max(l*(R1-R0)*.44,.20)*r.uniform(.9,1.12)*(1.55 if far==2 else 1.25 if far else 1.); rnd=r.random(); tilt=r.uniform(-.18,.18); dy=r.uniform(-.10,.10)*sp; P=[];U=[];Cc=[]; ts=(0,.55,1.) if not far else (0,1.)
        for q in ts:
          e=R0+(R1-R0)*q; yy=y+dy+sp*.62*(1-e)*min(1,L)-l*(.16*e+.40*e**2.4)*(1-.40*t); c=tp(y)*[1,0,1]+d*l*e+[0,yy,0]
          for j in(-1,0,1): P.append(c+s*wd*j*np.cos(tilt)+[0,wd*j*np.sin(tilt)-abs(j)*wd*.24,0]); U.append((u0+(u1-u0)*q,[v0,vm,v1][j+1])); Cc.append([np.clip((.24+.52*e**1.2+.26*t-(.05 if j else 0))*sh,.12,1),.30*e,rnd,1])
        I=[]
        for j in range(len(ts)-1):
          for q in(0,1): i=j*3+q; I+=[[i,i+1,i+4],[i,i+4,i+3]]
        P=np.array(P); b.add(P,nz((P-tp(y))*[1,0,1]/max(L,.4)*.9+[0,.62,0]),U,Cc,I)
  for k in range(3 if not far else 1):   # 树尖
    a=k*2.09+.3; d=np.array([np.cos(a),0,np.sin(a)]); c=tp(H-.42); s=np.cross(d,[0,1,0]); P=[c-s*.15+d*.04,c+s*.15+d*.04,tp(H)+[0,.42,0]+s*.008,tp(H)+[0,.42,0]-s*.008]; b.add(P,nz(d*.6+[0,.8,0]),[(u0+.02,v0+.05),(u0+.02,v1-.05),(u1,vm+.01),(u1,vm-.01)],[[.7,.3,.5,1]]*2+[[1,.35,.5,1]]*2,[[0,1,2],[0,2,3]])
  return b.out()
def crown2(b,blobs,cards,uvs,size,cen,R,H0,H1,r,flat=.8,bend=.22,wind=.6,up=.35): crown(b,blobs,cards,uvs,size,cen,R,H0,H1,r,flat,bend,wind,up)
def tree(seed,kind,far=False,uvs=None,den=None,size=None):
  """阔叶树四种剪影：wide 横展、tall 高瘦、lean 偏冠、tier 一层层的云片；树冠留洞，看得见枝干和天"""
  uvs=uvs or OA; pk=uvs is CH; r=np.random.default_rng(seed); b=B()
  if kind=='wide': top,rr=(np.array([.3,3.2,.1]),[(a,L,h,q) for a,L,h,q in((.2,3.3,4.7,1.45),(1.2,2.7,5.9,1.55),(2.3,3.2,5.0,1.35),(3.3,2.5,6.2,1.5),(4.2,3.4,4.5,1.25),(5.3,2.9,5.5,1.5),(0.7,1.2,7.0,1.6),(3.9,1.3,7.2,1.35))])
  elif kind=='tall': top,rr=(np.array([-.25,4.6,.2]),[(.4,1.7,4.6,1.15),(1.9,1.9,5.6,1.35),(3.2,1.6,4.9,1.05),(4.6,1.9,6.1,1.35),(5.7,1.6,6.9,1.3),(1.2,1.1,7.7,1.35),(3.6,1.2,8.2,1.25),(5.0,.4,9.3,1.15)])
  elif kind=='lean': top,rr=(np.array([1.3,3.7,-.3]),[(.0,2.5,5.2,1.55),(.9,2.3,6.3,1.5),(5.6,2.2,6.0,1.45),(5.0,2.2,4.7,1.1),(1.9,1.8,5.5,1.15),(2.8,2.3,5.8,1.0),(.3,.9,7.3,1.5)])
  else: top,rr=(np.array([.1,3.9,-.2]),[(.5,2.9,4.4,1.25),(2.5,2.6,4.9,1.2),(4.4,3.0,4.6,1.3),(1.5,2.1,6.4,1.25),(3.6,2.0,6.7,1.2),(5.6,2.1,6.5,1.25),(.0,.5,8.1,1.35)])
  j0=r.uniform(-.25,.25); tp=curve([0,-.35,0],np.array([-top[0]*.7,1.7,-top[2]*.8]),top,4 if far else 8); rd=np.linspace(.45,.22,len(tp)); rd[0]=.66; tube(b,tp,rd,5 if far else 9,BARK,ao=np.linspace(.84,.74,len(tp)),flare=0 if far else .8,seed=seed); blobs=[]
  for k,(a,L,h,q) in enumerate(rr):
    e=np.array([np.cos(a+j0)*L,h,np.sin(a+j0)*L])+top*[1,0,1]*.8; ki=len(tp)-1 if far else max(3,len(tp)-1-(k%3)); s=tp[ki]
    if (far and k<3) or (not far and k<6):
      q2=s+(e-s)*[.84,.94,.84]; dv=(q2-s)*[1,0,1]; sd_=np.array([-dv[2],0,dv[0]])*r.uniform(-.16,.16); n_=3 if far else 7; tt=np.linspace(0,1,n_)[:,None]; c=s*(1-tt)**3+3*(s+dv*.10+[0,(q2-s)[1]*.42+.25,0]+sd_)*tt*(1-tt)**2+3*(s+dv*.62+[0,(q2-s)[1]*.72,0]+sd_)*tt**2*(1-tt)+q2*tt**3; c[0]-=[0,.18,0]; r0_=rd[ki]*(.72 if k<3 else .52); tube(b,c,r0_*(1-np.linspace(0,1,n_))**.8+.010,4 if far else 7,BARK,ao=np.linspace(.74,.50,n_),wind=np.linspace(0,.25,n_),seed=k)
      if not far: blobs.append((q2-[0,.10,0],.60))   # 枝梢上包一小团叶子，不露秃尖
    fl=.72 if kind=='tier' else 1.; blobs.append((e+[0,.30,0],q*(1.06 if pk else 1)*r.uniform(.94,1.06)))
    if not far:
      for _ in range(2): a2=r.random()*6.28; blobs.append((e+np.array([np.cos(a2),r.uniform(-.35,.45),np.sin(a2)])*q*.88,q*r.uniform(.40,.56)))   # 大团边上再鼓两小团，轮廓有大有小
  hs=[q[0][1] for q in blobs]; cen=np.array([top[0]*.8,np.mean(hs)-.2,top[2]*.8]); crown(b,blobs,den or (2.9 if far else 10.5),uvs,size or (2.7 if far else 1.62),cen,4.3 if kind!='tall' else 3.4,min(hs)-1.2,max(hs)+1.3,r,flat=.70 if kind=='tier' else .82,wind=.6); return b.out()
def fern2(seed):
  r=np.random.default_rng(seed); b=B(); n=12; u0,v0,u1,v1=FE
  for k in range(n):
    a=k*6.283/n+r.uniform(-.22,.22); d=np.array([np.cos(a),0,np.sin(a)]); s=np.cross(d,[0,1,0]); L=r.uniform(.70,1.0)*(1 if k%3 else .72); w=.155*L; h=r.uniform(.50,.72)*(1 if k%3 else 1.35); P=[];U=[];Cc=[]; ts=(0,.25,.5,.75,1)
    for t in ts: x=L*(t-.10*t**3); y=h*(np.sin(t*2.35)/1.0)*.92-.20*h*t**3; c=d*x+[0,y,0]; P+=[c-s*w+[0,.035*np.sin(t*3),0],c,c+s*w+[0,.035*np.sin(t*3),0]]; vv=v1+(v0-v1)*t; U+=[(u0+.02,vv),((u0+u1)/2,vv),(u1-.02,vv)]; Cc+=[[.34+.62*t,.12+.6*t,(k*.37)%1,1]]*3
    I=[];[I.extend([[3*j,3*j+3,3*j+1],[3*j+1,3*j+3,3*j+4],[3*j+1,3*j+4,3*j+2],[3*j+2,3*j+4,3*j+5]]) for j in range(len(ts)-1)]; P=np.array(P); b.add(P,nz(P*[.7,0,.7]+[0,.65,0]),U,Cc,I)
  return b.out()
def vine(seed):
  """石台边上往下挂的藤：+z 是墙外，原点在台沿；一条条连着的长藤，上头一丛叶子，长短不一"""
  r=np.random.default_rng(seed); b=B(); n=8; u0,v0,u1,v1=WI
  for k in range(n):
    x=(k-(n-1)/2)*.155+r.uniform(-.05,.05); L=1.95*r.uniform(.30,1.)*(1.1-.40*abs(k-n/2)/(n/2)); q=int(r.integers(8)); ua=u0+(u1-u0)*(q*58+52-31)/512; ub=ua+(u1-u0)*62/512; w=.115*r.uniform(.9,1.2); P=[];U=[];Cc=[]; ts=(0,.12,.4,.7,1.)
    for t in ts: y=.05-L*max(0,t-.06); z=(-.12 if t==0 else .07+.03*np.sin(t*6+k)); px=x+.06*np.sin(t*5+k*2); P+=[[px-w*(1-.35*t),y,z],[px,y+.01,z+.035],[px+w*(1-.35*t),y,z]]; vv=v0+(v1-v0)*(.02+.60*t*L/1.95); g=.80-.30*t; U+=[(ua,vv),((ua+ub)/2,vv),(ub,vv)]; Cc+=[[g,.08+.45*t,(k*.37)%1,1]]*3
    I=[];[I.extend([[3*j,3*j+3,3*j+1],[3*j+1,3*j+3,3*j+4],[3*j+1,3*j+4,3*j+2],[3*j+2,3*j+4,3*j+5]]) for j in range(len(ts)-1)]; b.add(P,nz(np.array([[.0,.55,1.]]*len(P))+np.array(P)*[.8,0,0]),U,Cc,I)
  for k in range(7): x=(k-3)*.20+r.uniform(-.05,.05); sz=r.uniform(.26,.40); nrm=nz(np.array([r.uniform(-.4,.4),1.,.9])); card(b,[x,.05-.07*r.random(),.05+.05*r.random()],nrm,[r.uniform(-.5,.5),.3,1],sz,sz,BU[0],nz(nrm+[0,.4,.2]),[.92,.08,r.random(),1],.05)
  return b.out()
def dock2():
  """小码头加收边：两侧压边原木、靠岸一根门槛木和两根矮桩、几块压脚的石头"""
  b=B()
  for s in(-1,1): log(b,[-1.22,.055,1.47*s],[2.12,.055,1.47*s],.075,.068,8,ao=.95); log(b,[-1.30,-.35,1.47*s],[-1.30,.42,1.47*s],.105,.095,9); ring(b,[-1.30,.30,1.47*s],.108,.020)
  log(b,[-1.33,.015,-1.40],[-1.33,.015,1.40],.085,.085,9,ao=.98); return join(dock(),b.out())
def sign2():
  """路牌：顶上的红塑料锥换成一小片木檐"""
  global lathe; l0=lathe; lathe=lambda *a,**k:None
  try: b0=signpost()
  finally: lathe=l0
  b=B(); lathe(b,[(.0,2.27),(.05,2.245),(.155,2.13),(.150,2.10),(.0,2.10)],7,2); return join(b0,b.out())
def isle2(seed):
  """浮空岛：草顶、土层、下面一级级收小的碎岩，挂几块大小不一的石头"""
  rg=np.random.default_rng(seed); ph=rg.random(8)*6.28
  def f(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; th=np.arctan2(z,x); r=np.hypot(x,z); wob=1+.12*np.sin(th*3+ph[0])+.08*np.sin(th*5+ph[1])+.05*np.sin(th*8+ph[2]); d=np.clip(-y,0,1.4); st=d/.25+.55*np.sin(th*2+ph[3])+.30*np.sin(th*3+ph[5]); fl_=np.floor(st); fr=st-fl_; q=(fl_+ss(.45,1.,fr))*.25; n_=.10*np.sin(th*4+fl_*1.9+ph[6])+.07*np.sin(th*7+fl_*3.7)
    R=np.maximum((1-1.0*np.clip(q,0,1.15)**.75)*wob+n_*np.clip(d*3,0,1),-.2); o=np.maximum((r-R)*.62,y-.07-.03*np.sin(th*4+ph[4]))
    for k in range(4): a=ph[k]+k*1.6; c=np.array([np.cos(a)*(.10+.12*k),-.62-.13*((k*3)%4),np.sin(a)*(.10+.12*k)]); e=(p-c)/np.array([1.,2.3,1.]); o=smin(o,(np.abs(e).sum(-1)*.62+np.linalg.norm(e,axis=-1)*.38-.17+.015*k)*.7,.05)
    return o
  P0=sculpt(f,((-1.35,-1.45,-1.35),(1.35,.25,1.35)),.03,900,'isle',lambda z,y:np.full(z.shape+(3,),.5),(CO[0]+500,CO[1]+182,2,2)); y=P0['p'][:,1]; P0['c'][:,0]=np.where(y>0,1,np.clip(.95+.45*y,.35,1))*np.clip(P0['c'][:,0]+.15,.5,1); P0['c'][:,1]=0; P0['c'][:,2]=0; P0['c'][:,3]=1; P0['u'][:]=0
  i=P0['i']; p=P0['p'][i].reshape(-1,3); fn=np.cross(P0['p'][i[:,1]]-P0['p'][i[:,0]],P0['p'][i[:,2]]-P0['p'][i[:,0]]); fn=np.repeat(nz(fn),3,0); sm=P0['n'][i].reshape(-1,3); return dict(p=p,n=nz(.78*fn+.22*sm),u=np.zeros((len(p),2)),c=P0['c'][i].reshape(-1,4),i=np.arange(len(p)).reshape(-1,3))
def isleV2(seed):
  r=np.random.default_rng(seed); b=B(); u0,v0,u1,v1=WI
  for k in range(34):
    a=k*6.283/34+r.uniform(-.08,.08); d=np.array([np.cos(a),0,np.sin(a)]); s=np.cross(d,[0,1,0]); R_=.96+.05*np.sin(a*3+1); L=r.uniform(.10,.52)*(1 if k%3 else .5); w=.030; q=int(r.integers(8)); ua=u0+(u1-u0)*(q*58+21)/512; ub=ua+(u1-u0)*62/512; o=d*R_; P=[o*.93-s*w+[0,.07,0],o*.93+s*w+[0,.07,0],o*1.02-s*w+[0,.02,0],o*1.02+s*w+[0,.02,0],o*(1.0)-s*w*.5-[0,L,0],o*(1.0)+s*w*.5-[0,L,0]]; vv=(v0,v0+(v1-v0)*.06,v0+(v1-v0)*min(1,.1+L*1.2)); b.add(P,nz(d+[0,.5,0]),[(ua,vv[0]),(ub,vv[0]),(ua,vv[1]),(ub,vv[1]),(ua,vv[2]),(ub,vv[2])],[[.9,0,.4,1]]*4+[[.55,0,.4,1]]*2,[[0,2,1],[1,2,3],[2,4,3],[3,4,5]])
    if k%2: card(b,d*R_*.94+[0,.10,0],nz(d+[0,.7,0]),[0,1,.01],.20*r.uniform(.7,1.3),.20,BU[0],nz(d+[0,1.2,0]),[.85,0,r.random(),1],.03)
  return b.out()
def small(seed):
  """对岸山坡上的阔叶树：一根干 + 三团叶子，八十来个面"""
  r=np.random.default_rng(seed); b=B(); tube(b,[[0,-.4,0],[.1,2.6,0]],[.34,.2],4,BARK,ao=[.6,.5]); cen=np.array([0,4.6,0])
  for c,q,m in(((-1.3,4.2,.2),1.7,9),((1.4,4.6,-.2),1.8,9),((.1,6.1,0),1.9,10)): crown(b,[(np.array(c),q)],m/q/q,OA,2.7,cen,3.6,2.4,8.2,r,flat=.85,bend=0)
  return b.out()
def fpost():
  b=B(); log(b,[0,-.35,0],[.02,1.0,.01],.088,.074,7); return b.out()
ML={'fpost':fpost(),'grass':grass(1,10,.34,.044,.21),'grass_b':grass(2,10,.38,.041,.24),'pine':pine2(1),'pine_b':pine2(4,0,1.14,.5),'pineF':pine2(2,1),'pineF_b':pine2(6,1,1.18),'pineH':pine2(9,2),'oakH':small(3),'oak':tree(1,'wide'),'oak_b':tree(4,'tall'),'oak_c':tree(7,'lean'),'oak_d':tree(9,'tier'),'oakF':tree(2,'wide',True),'oakF_b':tree(5,'tall',True),'oakF_c':tree(8,'tier',True),
 'cherry':tree(6,'wide',uvs=CH,den=17,size=1.06),'cherry_b':tree(12,'lean',uvs=CH,den=18,size=1.04),'fern':fern2(1),'dock':dock2(),'sign':sign2(),'isle':isle2(21),'isleV':isleV2(5),'vine':vine(1),'vine_b':vine(2),**AN}
if __name__=='__main__':
  so_=(al>.93).astype(np.float32); f=im.copy(); a=so_[...,None].copy()
  for s in(1,2,4,8,16,40): w=cv2.GaussianBlur(so_,(0,0),s)[...,None]+1e-5; bb=cv2.GaussianBlur(im*so_[...,None],(0,0),s)/w; f=np.where(a>.5,f,bb); a=np.maximum(a,(w>.02)*1.)
  cv2.imwrite(OUT+'/leaf2.png',(np.concatenate([np.clip(f,0,1)[...,::-1],al[...,None]],-1)*255+.5).astype(np.uint8)); pv=np.clip(f*al[...,None]+(1-al[...,None])*np.array([.62,.75,.88]),0,1); cv2.imwrite(OUT+'/leaf2_prev.jpg',cv2.resize((pv[...,::-1]*255).astype(np.uint8),(1400,1400),interpolation=cv2.INTER_AREA))
  # 地面细节图（换掉公用 det0 里的土和岩两层）：土 = 踩实的细土 + 嵌在里面的小石子，没有虫爬一样的裂线；岩 = 干刷一样的石面颗粒、短裂纹、小坑
  S=1024; dt=cv2.imread(OUT+'/det0.png'); rr=np.random.default_rng(90)
  def tn(c,seed,o=5,g=.55,ay=1.):
    q=np.random.default_rng(seed); a=np.zeros((S,S),np.float32); s=0; G=1.
    for k in range(o): n=int(c*2**k); m=q.random((max(2,int(n*ay)),n)).astype(np.float32); m=np.pad(m,3,mode='wrap'); sy,sx=S/max(2,int(n*ay)),S/n; b_=cv2.resize(m,None,fx=sx,fy=sy,interpolation=cv2.INTER_CUBIC); a+=G*b_[int(3*sy):int(3*sy)+S,int(3*sx):int(3*sx)+S]; s+=G; G*=g
    return a/s
  so=.50+(tn(3,1,3)-.5)*.42+(tn(24,2,4,.7)-.5)*.30; gr=tn(170,3,2)-.5; so+=gr*.12; yy,xx=np.mgrid[0:S,0:S].astype(np.float32)
  for k in range(420):   # 小石子：受光面亮、背光面暗、脚下一圈影
    x,y=rr.random(2)*S; q=rr.uniform(2.2,5.5) if k>36 else rr.uniform(7,13); a=rr.random()*3.14; e=rr.uniform(.62,.95); br=rr.uniform(.50,.72); m=int(q*2.2)+3
    for X in(x-S,x,x+S):
      for Y in(y-S,y,y+S):
        i0,i1,j0,j1=int(max(0,X-m)),int(min(S,X+m)),int(max(0,Y-m)),int(min(S,Y+m))
        if i1<=i0 or j1<=j0: continue
        u=(xx[j0:j1,i0:i1]-X); w=(yy[j0:j1,i0:i1]-Y); p=u*np.cos(a)+w*np.sin(a); s=(-u*np.sin(a)+w*np.cos(a))/e; d=np.sqrt(p*p+s*s)/q; sh=np.exp(-np.clip(np.hypot(u-q*.35,w-q*.35)/q-.5,0,9)**2*3)*.20; Z=so[j0:j1,i0:i1]; Z-=sh*ss(.9,1.1,d); al_=ss(1.05,.88,d); lt=np.clip(1-d*d,0,1)**.5; Z[:]=Z*(1-al_)+al_*(br+.20*(-(u+w)/q*.5)*np.clip(d,0,1)+.10*lt-.05)
  rk=.60+(tn(13,11,5,.66)-.5)*.58; st=tn(70,12,3,.6,.45)-.5; rk+=st*.22; pit=ss(.74,.84,tn(60,13,2)); rk-=pit*.0
  for k in range(26):   # 短裂纹
    x,y=rr.random(2)*S; a=rr.random()*6.28; pts=[]
    for q in range(rr.integers(7,16)): pts.append((x,y)); a+=rr.normal(0,.42); x+=np.cos(a)*13; y+=np.sin(a)*13
    for ddx in(-S,0,S):
      for ddy in(-S,0,S):
        m=np.zeros((S,S),np.uint8); P_=np.array([(p[0]+ddx,p[1]+ddy) for p in pts])
        if P_[:,0].max()<0 or P_[:,0].min()>S or P_[:,1].max()<0 or P_[:,1].min()>S: continue
        cv2.polylines(m,[np.round(P_*16).astype(np.int32)],False,255,2,cv2.LINE_AA,4); rk-=cv2.GaussianBlur(m,(0,0),.8).astype(np.float32)/255*.26; rk+=np.roll(cv2.GaussianBlur(m,(0,0),1.2),(2,2),(0,1)).astype(np.float32)/255*.10
  g_=dt[...,2].astype(np.float32); g_=cv2.GaussianBlur(np.tile(g_,(3,3)),(0,0),1.1)[S:2*S,S:2*S]; g_=g_.mean()+(g_-g_.mean())*.80+(tn(90,41,3)-.5)*46; dt[...,2]=np.clip(g_,0,255)
  dt[...,1]=np.clip(so*255,0,255); dt[...,0]=np.clip(rk*255,0,255); cv2.imwrite(OUT+'/det0b.png',dt)
  hd={};bl=[];off=0
  for k,m in ML.items():
    n=np.concatenate([np.clip(np.round(m['n']*127),-127,127),np.zeros((len(m['p']),1))],1).astype('i1').tobytes(); i=np.asarray(m['i']).astype('<u2').tobytes(); i+=b'\0'*(-len(i)%4); assert len(m['p'])<65536
    d=m['p'].astype('<f4').tobytes()+n+np.clip(np.round(m['u']*65535),0,65535).astype('<u2').tobytes()+np.clip(np.round(m['c']*255*[.9,1,1,1]),0,255).astype('u1').tobytes()+i; hd[k]=[off,len(m['p']),len(m['i'])*3]; bl.append(d); off+=len(d); print(k,len(m['i']),'tris',np.round(m['p'].min(0),2),np.round(m['p'].max(0),2))
  j=json.dumps(hd).encode(); j+=b' '*(-len(j)%4); open(OUT+'/own_models.bin','wb').write(struct.pack('<I',len(j))+j+b''.join(bl)); print('own_models.bin',off//1024,'KB')
