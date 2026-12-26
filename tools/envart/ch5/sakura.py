#!/usr/bin/env python3
"""第五章的樱花：花图 sak5.png（左半开着的，右半是同一位置的花苞）、木头树皮石头细节 mat5.png、樱花树和回声巨树的模型 sak5.bin。
叶片卡在着色器里朝镜头展开（src/level/ch5_envbase.ts 的 sak 材质）：四个顶点都放在花团中心，vcol = 遮蔽、大小 / 4 米、开花先后、滚转（<.5）或垂枝长宽比（≥.5）。"""
import numpy as np, cv2, json, os, struct, sys
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/e5'); exec(open(D+'/../veg.py').read().split("RS=[(1,")[0])
hexc=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255
W,Hh,SS=2048,2048,2; im=np.zeros((Hh*SS,W*SS,3),np.float32); al=np.zeros((Hh*SS,W*SS),np.float32)
def poly(P,col,a=1.):
  P=np.asarray(P,float)*SS; x0,y0=np.maximum(np.floor(P.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(P.max(0)).astype(int)+2,(W*SS,Hh*SS))
  if x1<=x0 or y1<=y0: return
  m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[np.round((P-[x0,y0])*16).astype(np.int32)],255,cv2.LINE_AA,4); m=m.astype(np.float32)/255*a; k=m[...,None]; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-k)+k*np.asarray(col,np.float32); al[y0:y1,x0:x1]=np.maximum(al[y0:y1,x0:x1],m)
ell=lambda x,y,rx,ry,a,col,n=10:(lambda t:poly(np.stack([x+rx*np.cos(t)*np.cos(a)-ry*np.sin(t)*np.sin(a),y+rx*np.cos(t)*np.sin(a)+ry*np.sin(t)*np.cos(a)],1),col))(np.arange(n)*6.2832/n)
# 一片花瓣：根细、肩宽、顶上有个小缺口
_t=np.array([0,.18,.42,.66,.86,.97]); _w=np.array([.05,.20,.36,.42,.33,.13]); PET=np.vstack([np.stack([_t,_w],1),[[.89,0]],np.stack([_t,-_w],1)[::-1]])
def flower(x,y,s,rot,sq,sa,c,lit,full=True):
  """s 半径，sq 压扁多少（侧过来的花），sa 压扁的方向"""
  ca,sa_=np.cos(sa),np.sin(sa); T=np.array([[ca,-sa_],[sa_,ca]])@np.diag([1,sq])@np.array([[ca,sa_],[-sa_,ca]]); at=lambda P:np.asarray(P)@T.T+[x,y]
  for k in range(5):
    b=rot+k*1.2566; R_=np.array([[np.cos(b),-np.sin(b)],[np.sin(b),np.cos(b)]]); P=(PET*[s,s])@R_.T; up=-np.sin(b); q=lit*(1+.07*up+(.03 if k%2 else -.02)); poly(at(P),np.clip(c*q,0,1))
    if full: poly(at((PET*[s*.62,s*.42]+[s*.02,0])@R_.T),np.clip(c*q*np.array([.985,.87,.92]),0,1))
  if full:
    ell(x,y,s*.15,s*.15*sq,sa,np.clip(hexc('#dd8ba4')*lit*1.05,0,1))
    for k in range(6): b=rot+.6+k*1.047; p=at([[np.cos(b)*s*.34,np.sin(b)*s*.34]])[0]; ell(p[0],p[1],s*.055,s*.055,0,np.clip(hexc('#ffe39a')*lit,0,1),6)
def leaf_(x,y,a,L,c):
  t=np.linspace(0,1,7); h=L*.22*np.sin(np.pi*np.clip(t*.93+.04,0,1)); nx,ny=-np.sin(a),np.cos(a); cx,cy=x+np.cos(a)*L*t,y+np.sin(a)*L*t; poly(np.vstack([np.stack([cx+nx*h,cy+ny*h],1),np.stack([cx,cy],1)[::-1]]),c*1.08); poly(np.vstack([np.stack([cx-nx*h,cy-ny*h],1),np.stack([cx,cy],1)[::-1]]),c*.88)
PK=[hexc(h) for h in('#f4b9cc','#f8ccda','#fbdce6','#fdebf1','#fff6f8')]
def puff(ox,oy,seed):
  """一团花：先铺暗一点的，越往上越亮；边上参差不齐，露几处空"""
  r=np.random.default_rng(seed); lob=[(ox+256+np.cos(a)*q*150,oy+258+np.sin(a)*q*130,R_) for a,q,R_ in [(r.random()*6.28,0,150)]+[(k*6.283/6+r.uniform(-.3,.3),1,r.uniform(72,104)) for k in range(6)]]
  for pas,(n,s0,s1,lit) in enumerate([(230,17,24,.84),(210,17,25,.95),(140,18,26,1.03)]):
    for k in range(n):
      lx,ly,lr=lob[int(r.integers(len(lob)))]; a=r.random()*6.283; q=np.sqrt(r.random())*(1.02,.92,.80)[pas]; x,y=lx+np.cos(a)*q*lr,ly+np.sin(a)*q*lr*.92; s=r.uniform(s0,s1)
      if pas==2: y-=lr*.16
      if not(ox+s+4<x<ox+508-s and oy+s+4<y<oy+508-s): continue
      h=np.clip((y-ly)/lr,-1,1); c=PK[int(np.clip(round(pas*1.35+r.normal(0,.7)-h*.6),0,4))]; flower(x,y,s,r.random()*6,r.uniform(.55,1),r.random()*3.14,c,lit*(1-.10*h),pas>0)
def spray(ox,oy,seed):
  """散枝：几根细枝，花一朵两朵地开着，中间透空；给树冠外圈用"""
  r=np.random.default_rng(seed); B_=[]; col=hexc('#8a6a5e')
  for k in range(7): a=k*.898+r.uniform(-.25,.25); twig(ox+256,oy+262,a,r.uniform(128,160),3.6,r,1,col,B_)
  for pas in range(2):
    for x,y,a in B_:
      for j in range(2 if pas else 3):
        s=r.uniform(17,25); x_,y_=x+r.normal(0,15),y+r.normal(0,15)
        if ox+s+6<x_<ox+506-s and oy+s+6<y_<oy+506-s: flower(x_,y_,s,r.random()*6,r.uniform(.5,1),r.random()*3.14,PK[int(np.clip(round(pas*2+r.normal(0,.8)),0,4))],(.86,1.03)[pas],True)
def twig(x0,y0,a,L,w,r,dep,col,buds):
  n=6; x,y=x0,y0; P=[(x,y)]
  for k in range(n): a+=r.normal(0,.16); x+=np.cos(a)*L/n; y+=np.sin(a)*L/n; P.append((x,y))
  P=np.array(P); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-6; N_=np.stack([-d[:,1],d[:,0]],1); ww=np.linspace(w,w*.45,len(P))[:,None]; poly(np.vstack([P+N_*ww,(P-N_*ww)[::-1]]),col); poly(np.vstack([P-N_*ww*.2,(P-N_*ww)[::-1]]),np.clip(col*1.35,0,1))
  for k in range(1,len(P)):
    if dep>0 and r.random()<.85: twig(*P[k],a+r.choice([-1,1])*r.uniform(.45,.95),L*r.uniform(.42,.62),w*.6,r,dep-1,col,buds)
    buds.append((*P[k],a))
def bud(x,y,a,s,r):
  c=[hexc('#f6b9ca'),hexc('#fbd6e0'),hexc('#ee9db4')][int(r.integers(3))]; st=np.array([x+np.cos(a)*s*.9,y+np.sin(a)*s*.9+s*.4]); poly([(x-1,y),(x+1,y),(st[0]+1,st[1]),(st[0]-1,st[1])],hexc('#7c8a45')); ell(st[0],st[1],s*.62,s*.42,a+.3,c); ell(st[0]-s*.1,st[1]-s*.16,s*.30,s*.16,a+.3,np.clip(c*1.28+.06,0,1)); ell(st[0]-np.cos(a)*s*.45,st[1]-np.sin(a)*s*.45,s*.24,s*.26,a,hexc('#8d4a4a'))
def buds(ox,oy,seed):
  r=np.random.default_rng(seed); B_=[]; col=hexc('#a5857a')
  for k in range(8): a=k*.785+r.uniform(-.25,.25); twig(ox+256,oy+270,a,r.uniform(135,172),4.4,r,2,col,B_)
  for x,y,a in B_:
    for j in range(2):
      x_,y_=x+r.normal(0,5),y+r.normal(0,5)
      if r.random()<.13 and ox+16<x_<ox+496 and oy+16<y_<oy+490: bud(x_,y_,a+r.normal(0,.8),r.uniform(9,13),r)
    if r.random()<.42 and ox+30<x<ox+480 and oy+30<y<oy+480: leaf_(x,y,a+r.normal(0,.6),r.uniform(14,22),hexc(['#b9c878','#a4b868'][int(r.integers(2))]))
def strand(ox,oy,w,seed,open_):
  """垂枝：一根细枝挂下来，花一簇一簇（宽 w，高 512，上下能接上）"""
  r=np.random.default_rng(seed); x=lambda y:ox+w/2+np.sin(y/512*6.283)*w*.05; col=hexc('#5f4a3e'); ys=np.linspace(0,512,30); P=np.array([(x(y),oy+y) for y in ys]); wt=2.4 if open_ else 7.5; col=col if open_ else hexc('#a98a78'); poly(np.vstack([P+[wt,0],(P-[wt,0])[::-1]]),col)
  if open_:
    for pas,(n,lit) in enumerate([(95,.82),(82,.95),(52,1.05)]):
      for k in range(n):
        y=r.uniform(14,498); cl=.55+.45*np.sin(y/512*6.283*4+seed); q=w*.40*(.35+.65*cl)*(1,.85,.66)[pas]; xx=x(y)+r.uniform(-1,1)*q; s=r.uniform(17,25)
        if ox+s+2<xx<ox+w-s-2: flower(xx,oy+np.clip(y,s+2,510-s),s,r.random()*6,r.uniform(.5,1),r.random()*3.14,PK[int(np.clip(round(pas*1.2+r.normal(0,.7)),0,4))],lit,pas>0)
    for k in range(0): y=r.uniform(20,480); leaf_(x(y),oy+y,r.choice([.6,2.5])+r.normal(0,.3),r.uniform(20,30),hexc('#9a8a48'))
  else:
    for k in range(64):
      y=r.uniform(10,494); sg=r.choice([-1,1]); L=r.uniform(6,w*.22); poly([(x(y),oy+y),(x(y)+1.5,oy+y+2),(x(y)+sg*L,oy+y+L*.8+1.6),(x(y)+sg*L,oy+y+L*.8)],col); bud(x(y)+sg*L,oy+min(y+L*.8,490),1.57+r.normal(0,.5),r.uniform(12,17),r)
# 花簇：bl_plants.py 用 Blender 拍好的格子（$OUT/bl/）。左半开着的、右半同一位置是花苞；四行：染井吉野两团 | 散枝 + 两条垂枝 | 八重樱 | 山樱（带红褐嫩叶）
im=np.zeros((Hh,W,3),np.float32); al=np.zeros((Hh,W),np.float32)
def cellbl(n,ox,oy,w=512,flip=False):
  a=cv2.imread(f'{OUT}/bl/{n}.png',-1).astype(np.float32)/255; h=a.shape[0]
  if w==256: a=a[:,h//4:h*3//4]
  if flip: a=a[:,::-1]
  k=a[...,3:]; q=cv2.resize(np.dstack([a[...,:3]*k,k]),(w,512),interpolation=cv2.INTER_AREA); A=q[...,3]; im[oy:oy+512,ox:ox+w]=(q[...,:3]/np.maximum(A,1e-3)[...,None])[...,::-1]; al[oy:oy+512,ox:ox+w]=np.clip(A*1.12-.02,0,1)
for n,x_,y_,w_1,b_,fl_ in(('somA',0,0,512,'b_som',0),('somB',512,0,512,'b_som',1),('somS',0,512,512,'b_somS',0),('shiT',512,512,256,'b_T',0),('shiU',768,512,256,'b_U',0),('yaeA',0,1024,512,'b_yae',0),('yaeS',512,1024,512,'b_yae',1),('yamA',0,1536,512,'b_yam',1),('yamS',512,1536,512,'b_yam',0)): cellbl(n,x_,y_,w_1); cellbl(b_,x_+1024,y_,w_1,bool(fl_))
w_=cv2.GaussianBlur(al,(0,0),10)[...,None]; bl=cv2.GaussianBlur(im*al[...,None],(0,0),10)/np.maximum(w_,1e-4); w2=cv2.GaussianBlur(al,(0,0),40)[...,None]; b2=cv2.GaussianBlur(im*al[...,None],(0,0),40)/np.maximum(w2,1e-5); un=np.where(w_>.004,bl,b2); a3=np.clip(al*1.15,0,1)[...,None]; pm=im; im=un*(1-a3)+pm*a3
cv2.imwrite(OUT+'/sak5.png',np.clip(np.dstack([im[...,::-1],al])*255+.5,0,255).astype(np.uint8)); cv2.imwrite(OUT+'/sak5_prev.jpg',(np.clip(im[...,::-1]*al[...,None]+np.array([.72,.62,.55])*(1-al[...,None]),0,1)*255).astype(np.uint8))
# ---- 木纹 R、樱花树皮 G、细麻面 B（512 可平铺）----
n=1024; r=np.random.default_rng(1)
def pn(sx,sy,seed,o=4):
  r_=np.random.default_rng(seed); f=np.fft.rfft2(r_.normal(size=(n,n))); ky=np.fft.fftfreq(n)[:,None]*n; kx=np.fft.rfftfreq(n)[None]*n; a=np.fft.irfft2(f*np.exp(-((kx/sx)**2+(ky/sy)**2)),s=(n,n)); return a/a.std()
N1=lambda a:np.clip((a-a.mean())/a.std()*.17+.5,0,1); g=N1(pn(3,26,2)*1.+pn(2,70,3)*.55+np.sin((np.arange(n)[:,None]/n*6.2832*9+pn(2,4,4)*2.6))*.75+pn(9,170,5)*.35)   # 纹路沿 x（长度方向）拉长
def wor(cx,cy,seed,warp):                              # 一片片竖着的老树皮：裂缝深、块面大，每块明暗不同
  rr=np.random.default_rng(seed); yy,xx=np.mgrid[0:n,0:n]/n; xx=xx+warp*pn(5,3,seed+1); yy=yy+warp*1.6*pn(4,3,seed+2); X_=xx*cx; Y_=yy*cy; f1=np.full((n,n),9.); f2=f1.copy(); idv=np.zeros((n,n)); gx=np.zeros((n,n)); J=rr.random((cy,cx,3))
  for a in range(-1,2):
    for b_ in range(-1,2):
      ix=np.floor(X_).astype(int)+a; iy=np.floor(Y_).astype(int)+b_; q=J[iy%cy,ix%cx]; dx=ix+.15+.7*q[...,0]-X_; dy=iy+.15+.7*q[...,1]-Y_; d=np.sqrt(dx*dx+dy*dy); m=d<f1; f2=np.where(m,f1,np.minimum(f2,d)); idv=np.where(m,q[...,2],idv); gx=np.where(m,dx,gx); f1=np.where(m,d,f1)
  return f2-f1,idv,gx
e1,i1,g1=wor(15,3,31,.010); e2,i2,g2=wor(34,8,41,.008); ssn=lambda a,b_,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b_-a),0,1))
bk=(.24+.34*i1+.16*g1)+.20*ssn(0,.30,e1)+.09*(i2-.5)*2*ssn(0,.2,e2)+.035*pn(40,7,9); bk=np.clip(bk*(.30+.70*ssn(.0,.16,e1))*(.86+.14*ssn(0,.12,e2)),0,1); bk=cv2.GaussianBlur(bk.astype(np.float32),(0,0),1.2); bk=np.clip((bk-bk.mean())/bk.std()*.135+.5,0,1); fine=N1(pn(120,120,11)+.8*pn(40,40,12)+.6*pn(12,12,13))
cv2.imwrite(OUT+'/mat5.png',(np.dstack([fine,bk,g])*255).astype(np.uint8))
# ---- 樱花树皮 bark5：光滑的底，一圈圈横着的皮孔，几道竖裂（512 米制可平铺）----
rb_=np.random.default_rng(12); Bk=np.full((n,n),.52,np.float32); Bk+=.040*pn(26,3,51)+.055*pn(4,3,52)+.022*pn(60,16,53)
for k in range(150):                                     # 皮孔：扁扁的小鼓包，中间一道深缝，几个排成一行
  y=int(rb_.random()*n); x=rb_.random()*n
  for q in range(int(rb_.integers(1,4))):
    w5=rb_.uniform(14,44); h5=rb_.uniform(4.2,7.5); x5=(x+q*rb_.uniform(50,120))%n; y5=(y+rb_.normal(0,4))%n; yy=np.arange(int(y5-h5*3),int(y5+h5*3)+1); xx=np.arange(int(x5-w5*1.3),int(x5+w5*1.3)+1); Y,X=np.meshgrid(yy,xx,indexing='ij'); e=((X-x5)/w5)**2+((Y-y5)/h5)**2; v=np.exp(-e*1.6)*.20-np.exp(-((X-x5)/w5/.8)**2*1.6-((Y-y5)/(h5*.30))**2)*.24-np.exp(-((X-x5)/w5)**2*1.5-((Y-y5-h5*1.5)/h5)**2)*.10; np.add.at(Bk,(yy[:,None]%n,xx[None]%n),v*rb_.uniform(.18,.42))
for k in range(13):                                      # 竖裂：细，时断时续，两边微微翘起
  y=np.arange(n); x5=rb_.random()*n+14*np.sin(y/n*6.283*int(rb_.integers(1,4))+rb_.random()*6)+5*np.sin(y/n*6.283*7+k); on=np.clip(np.sin(y/n*6.283*int(rb_.integers(1,4))+rb_.random()*6)*1.6+.3,0,1); wd=rb_.uniform(2.2,4.6)
  for dx in range(-22,23): v=(-.46*np.exp(-(dx/wd)**2)+.11*np.exp(-((abs(dx)-wd*2.6)/(wd*1.5))**2))*on; Bk[y,(x5+dx).astype(int)%n]+=v
Bk=cv2.GaussianBlur(Bk,(0,0),.8); cv2.imwrite(OUT+'/bark5.png',(np.clip(Bk,0,1)*255).astype(np.uint8))
# ---- 落花图：R 花瓣、G 先后（密度到了才出现）、B 明暗 ----
n=1024; pm_=np.zeros((n,n,3),np.float32); pm_[...,1]=.5; r=np.random.default_rng(4)
def petal(x,y,s,a,rank,sh):
  P=(PET-[.5,0])*[s,s*r.uniform(.75,1.05)]; c_,s_=np.cos(a),np.sin(a); P=P@np.array([[c_,s_],[-s_,c_]])
  for dx in(-n,0,n):
    for dy in(-n,0,n):
      Q=P+[x+dx,y+dy]
      if Q.max(0).min()<-4 or Q.min(0).max()>n+4: continue
      x0,y0=np.maximum(np.floor(Q.min(0)).astype(int)-4,0); x1,y1=np.minimum(np.ceil(Q.max(0)).astype(int)+5,n)
      if x1<=x0 or y1<=y0: continue
      m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[np.round((Q-[x0,y0])*16).astype(np.int32)],255,cv2.LINE_AA,4); e=cv2.dilate(m,np.ones((7,7),np.uint8))>0; k=(m/255.)[...,None]; t=pm_[y0:y1,x0:x1]; yy,xx=np.mgrid[y0:y1,x0:x1]; g=np.clip(.5+((xx-x-dx)*c_+(yy-y-dy)*s_)/s,0,1)
      rim=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9),np.uint8)),(0,0),2.2)/255.; t[...,2]*=1-.55*rim*(1-m/255.); t[...,1]=np.where(e,rank,t[...,1]); t[...,0]=np.maximum(t[...,0],m/255.); t[...,2]=t[...,2]*(1-k[...,0])+k[...,0]*np.clip(sh*(.46+.60*g),0,1)
for k in range(2300): u_=1-k/2300; petal(r.random()*n,r.random()*n,r.uniform(17,42),r.random()*6.283,.06+.86*u_**.75,r.uniform(.62,1.08))
cv2.imwrite(OUT+'/petal5.png',(pm_[...,::-1]*255).astype(np.uint8))
# ---- 树 ----
U=lambda cx,cy,w=512,h=512,m=5:((cx+m)/W,(cy+m)/Hh,(cx+w-m)/W,(cy+h-m)/Hh); PUF=[U(0,0),U(512,0),U(0,512)]; STR=[U(512,512,256,512,2),U(768,512,256,512,2)]; YAE=[U(0,1024),U(512,1024)]; YAM=[U(0,1536),U(512,1536)]
def put(b,c,s,uv,nrm,ao,thr,a):
  u0,v0,u1,v1=uv; b.add(np.tile(np.asarray(c,float),(4,1)),nz(np.asarray(nrm,float)),[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],[ao,np.clip(s/4,0,1),thr,a],[[0,1,2],[0,2,3]])
FORK=[None]
LQ=[]                                                    # 大枝小枝先记下来，等花团都摆好再做：越靠近花团收得越细，伸进花里的一截染上花的暗色（vcol.b）
def barkL(*a,**k): LQ.append((a,k))
def trunk(b,tp,rd,sides,ao0,ao1,flare=0.,seed=0):
  """树干：顶上收成一个圆头，几根大枝从圆头里分出来，接口不像套筒"""
  tp=np.asarray(tp,float); rd=np.asarray(rd,float); d=nz(tp[-1]-tp[-2]); r1=rd[-1]; tube(b,np.vstack([tp,tp[-1]+d*r1*.55,tp[-1]+d*r1*.95,tp[-1]+d*r1*1.12]),np.concatenate([rd,[r1*.86,r1*.50,.01]]),sides,(0,0,1,1),wind=np.zeros(len(tp)+3),ao=np.append(np.linspace(ao0,ao1,len(tp)),[ao1]*3),flare=flare,seed=seed)
SHT=[False]
TUF=[]
SKT=[]                                                   # 枝条进花的地方：围一小圈散枝花，把切口遮成参差的
def flushL(BL,flat):
  """做枝条：从起点到碰到花为止，一路匀匀地收细，进花时只剩手指粗，再往里 0.45 米收尖；整根都在花里的不做，免得从花缝里漂出一截木头"""
  RB=lambda br:np.array([br*1.30+.40,br*flat*1.30+.40,br*1.30+.40]); SKT.clear(); TUF.clear()
  for a,k in LQ:
    b,q,rd,sides,ao0,ao1=a[:6]; w0,w1=(list(a[6:8])+[0.,0.])[:2]; q=np.asarray(q,float); rd=np.asarray(rd,float); n0=len(q); n1=33; x=np.linspace(0,n0-1,n1); q=np.stack([np.interp(x,range(n0),q[:,j]) for j in range(3)],1); rd=np.interp(x,range(n0),rd); sl=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))])
    z5=(k.get('seed',0)*2.4+q[0,0]*7+q[0,2]*5); d5=nz(q[-1]-q[0]); s5=nz(np.cross(d5,[.13,1.,.21])); t5=np.cross(d5,s5); w5=np.clip(sl/.45,0,1)*np.clip((sl[-1]-sl)/.6,0,1)*min(1.,sl[-1]/1.4); q=q+np.outer(w5*(.075*np.sin(sl*3.3+z5)+.030*np.sin(sl*7.9+z5*2)),s5)+np.outer(w5*(.060*np.sin(sl*2.7+z5*1.7)+.022*np.sin(sl*8.7+z5)),t5)
    m=np.min([(np.linalg.norm((q-bc)/RB(br),axis=1)-1.)*(br+.40) for bc,br in BL],0); TWG.append((q[::4],np.minimum(rd[::4],.055)))
    if m[0]<(.02 if rd[0]>.10 else .40): continue                                  # 根部就贴着花的小枝不做：看不到从哪里长出来，像漂在花里的小棍
    h=np.where(m<.02)[0]; si=float(sl[h[0]]) if len(h) else sl[-1]; ri=min(.030,rd[0]*.38) if len(h) else .006; u=np.clip(sl/max(si,.05),0,1); r5=ri+(rd[0]-ri)*(.62*(1-u)**2.6+.38*(1-u)); r5=np.where(sl>si,np.interp(sl,[si,si+.45],[ri,.004]),r5); r5=np.minimum(r5,np.maximum(rd,ri)) if rd[0]<.09 else r5
    n2=max(4,int(np.searchsorted(sl,si+.45))+1); n2=min(n2,n1); ins=np.clip((1.05-m)/1.25,0,1); keep=np.unique(np.round(np.linspace(0,n2-1,min(n2,9))).astype(int)); q2,r2,i2=q[keep],r5[keep].copy(),ins[keep]; r2[-1]=.004; nk=len(keep)
    tube(b,q2,r2,sides,(0,0,1,1),wind=np.linspace(w0,w1,nk),ao=np.linspace(ao0,ao1,nk),flare=k.get('flare',0.),seed=k.get('seed',0)); b.c[-1]=C_=np.array(b.c[-1]); C_[:,2]=np.repeat(.5+.5*i2,len(C_)//nk)
    if rd[0]>.10 and SHT[0]:                               # 露在外面的一截上长出几根小枝，伸进花里
      rq=np.random.default_rng(int(abs(z5)*1000)%99991)
      for u5 in (.24,.38,.52):
        i5=int(np.searchsorted(sl,si*u5)); p5=q[min(i5,n1-2)]; e5=nz(d5*[1,.6,1]*.5+rq.normal(0,.55,3)*[1,.25,1]+[0,.62,0]); L5=rq.uniform(.75,1.25); c5=curve(p5,p5+e5*L5*.5+rq.normal(0,.09,3),p5+e5*L5+[0,.12,0],5); m5=min(float(np.interp(sl[min(i5,n1-2)],sl,r5))*.62,.036); mm=np.min([(np.linalg.norm((c5-bc)/RB(br),axis=1)-1.)*(br+.40) for bc,br in BL],0)
        if mm[-1]>-.05: continue
        tube(b,c5,np.array([m5,m5*.78,m5*.58,m5*.40,.004]),4,(0,0,1,1),wind=np.linspace(w0+(w1-w0)*u5,w1+.05,5),ao=[ao0,ao1,ao1,ao1,ao1]); b.c[-1]=C5_=np.array(b.c[-1]); C5_[:,2]=np.repeat(.5+.5*np.clip((1.05-mm)/1.25,0,1),5)
    if rd[0]>.10:
      rq=np.random.default_rng(int(abs(z5)*977)%99991)
      for u5 in rq.uniform(.30,1.02,6): i5=min(int(np.searchsorted(sl,si*u5)),n1-1); o5=nz(rq.normal(0,1,3)); TUF.append((q[i5]+o5*(float(r5[i5])+rq.uniform(.02,.09)),rq.uniform(.20,.40)))
    if len(h) and rd[0]>.06: SKT.append((q[h[0]],nz(q[min(h[0]+1,n1-1)]-q[max(h[0]-1,0)]),rd[0]))
  LQ.clear()
GAP=[1.5]
def lift(BL,fork,flat):
  """树杈四周留空：太靠近树杈的花团往外往上推，看得见枝条是怎么从树干分出去的"""
  o=[]
  for bc,br in BL:
    bc=np.asarray(bc,float); v=bc-fork; need=br*flat*1.15+.30+GAP[0]
    for _ in range(20):
      if np.linalg.norm(bc-fork)>=need: break
      bc=bc+nz(v*[1,.4,1]+[0,.55,0])*.12
    o.append((bc,br))
  return o
def ribbon(b,P,w,ao,op,start=0):
  """垂枝：一整条带子，从上到下连着；每一节的上下两头和邻居共用同一点，风吹起来一起弯（着色器里 vcol.a=1 只往两边展开）"""
  for i in range(len(P)-1):
    u0,v0,u1,v1=STR[(i+start)%2]; o_=nz(np.array([P[i][0],0,P[i][2]])+1e-6); b.add(np.array([P[i+1],P[i+1],P[i],P[i]],float),nz(o_*.9+[0,.35,0]),[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],[[ao[i+1],w[i+1]/4,op[i+1],1.],[ao[i+1],w[i+1]/4,op[i+1],1.],[ao[i],w[i]/4,op[i],1.],[ao[i],w[i]/4,op[i],1.]],[[0,1,2],[0,2,3]])
class Under:
  """花冠底边在哪里：给一个位置，返回那一带最低的花的高度"""
  def __init__(s,b): s.P=np.concatenate([np.asarray(x_) for x_ in b.p])[::4]; from scipy.spatial import cKDTree as K_; s.t=K_(s.P[:,[0,2]])
  def y(s,x,z,rr=.75): i=s.t.query_ball_point([x,z],rr); return np.percentile(s.P[i,1],7) if len(i)>=4 else None
def drops(b,Q,W_,ao,O,r,k=1.):
  """一条垂枝：沿走向 Q 一小把一小把地挂花（花把都朝镜头，上密下疏）"""
  L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]); s=.05; n=0
  while s<L[-1]:
    tt=s/L[-1]; w5=k*(.188-.090*tt**1.1)*r.uniform(.72,1.30); p=np.array([np.interp(s,L,Q[:,j]) for j in range(3)])+r.normal(0,1,3)*[.022,0,.022]*(1-.5*tt); a_=float(np.interp(s,L,ao)); u=STR[int(r.integers(2))]; o_=nz(np.array([p[0],0,p[2]])+1e-6)
    put(b,p,w5,u if r.random()<.5 else(u[2],u[1],u[0],u[3]),nz(o_*.9+[0,.35,0]),np.clip(a_+r.normal(0,.03),.3,1),float(np.interp(s,L,O)),.75); s+=w5*2*(.50+.10*tt)*r.uniform(.86,1.14); n+=1
  return n
def strand(p,lo,wd,sway,ph,out=0.):
  """一条垂枝的走向：上半截直，下面轻轻飘；越往下越细，最后收尖"""
  L=max(p[1]-lo,.3); y=p[1]; Q=[];W=[];O=[]; o=nz(np.array([p[0],0,p[2]])+1e-6)
  while True:
    tt=min(1.,(p[1]-y)/L); sw=np.sin(tt*2.4+ph)-np.sin(ph); Q.append([p[0]+sw*sway[0]+o[0]*out*tt,y,p[2]+sw*sway[1]+o[2]*out*tt]); W.append(wd*(1.-.80*tt**1.3)); O.append(np.clip(.28+.60*tt,0,1))
    if tt>=1. or len(Q)>40: break
    y=max(lo,y-max(W[-1]*1.75,.16))
  W[-1]=.03; return np.array(Q),np.array(W),np.array(O)
TWG=[]                                                   # 这棵树的细枝：花从枝条中段开始一簇簇长出来，越往外越密，枝条慢慢没进花里，不是插进一团花就断掉
def bark(b,pts,rad,sides,ao0,ao1,w0=0.,w1=0.,flare=0.,seed=0): m=len(pts); tube(b,pts,rad,sides,(0,0,1,1),wind=np.linspace(w0,w1,m),ao=np.linspace(ao0,ao1,m),flare=flare,seed=seed)
LIMB={}
def tree(seed,H=5.6,R=3.2,limbs=4,lean=.35,flat=.62):
  """染井吉野：树干不高就分叉，大枝往外上方张开，树冠像一把撑开的伞，花一团一团，中间露出枝条"""
  r=np.random.default_rng(seed); t=B(); c=B(); f=B(); a0=r.random()*6.283; fork=np.array([r.normal(0,.12)+lean*.35,1.55,r.normal(0,.12)])
  FORK[0]=fork; TWG.clear(); LQ.clear(); LIMB[seed]=(a0,limbs); tp=curve([0,-.4,0],[-lean*.3,.7,.05],fork,6); tp=curve([0,-.4,0],[-lean*.3,.7,.05],fork,9); GAP[0]=1.45; SHT[0]=True; trunk(t,tp,np.interp(np.linspace(0,5,9),range(6),[.34,.24,.205,.195,.20,.215]),14,.55,.75,flare=.9,seed=seed); BL=[]
  for k in range(limbs):
    a=a0+k*6.283/limbs+r.uniform(-.28,.28); d=np.array([np.cos(a),0,np.sin(a)]); L=R*r.uniform(.72,.95); e=d*L+[0,H*r.uniform(.60,.74),0]; mid=fork+(e-fork)*[.42,.42,.42]+[0,.55,0]; q=curve(fork-[0,.12,0],mid,e,7); barkL(t,q,[.155,.118,.088,.064,.044,.026,.008],7,.75,.9,.0,.22,seed=k)
    for t_,s_ in((.62,.66),(.80,.88),(1.,.88)): i=t_*6; p=q[int(i)] if t_==1. else q[int(i)]+(q[int(i)+1]-q[int(i)])*(i%1); BL.append((p+[0,.35,0]+d*.1,s_*r.uniform(.88,1.1)))
    for j in range(3):                                   # 二级枝：往两边和上面岔开
      i=2+j; s0=q[i]; a2=a+(1 if (j+k)%2 else -1)*r.uniform(.6,1.15); d2=np.array([np.cos(a2),0,np.sin(a2)]); e2=s0+d2*r.uniform(.9,1.5)*R/3.2+[0,r.uniform(.7,1.35),0]; q2=curve(s0-(e2-s0)*.10,s0+(e2-s0)*.5+[0,.25,0],e2,5); barkL(t,q2,[.080,.060,.042,.024,.006],4,.82,.95,.1,.25,seed=j); BL.append((e2+[0,.12,0],r.uniform(.62,.86))); BL.append(((s0+e2)/2+[0,.25,0],r.uniform(.45,.62)))
  top=fork+[0,H*.52,0]+r.normal(0,.12,3); q=curve(fork,fork+[.15,H*.28,-.1],top,5); barkL(t,q,[.175,.13,.09,.05,.012],6,.75,.9,0,.2,seed=9); BL+=[(top+[0,.2,0],.95),(top+[.75,-.40,.4],.80),(top+[-.65,-.35,-.6],.82),(top+[.1,-.5,-.85],.72),(top+[-.4,-.45,.75],.74)]
  fill(c,f,BL,r,PUF[:2],PUF[2],flat,R,H)
  return t.out(),c.out(),f.out()
def fill(c,f,BL,r,cells,spr,flat,R,H,dens=1.,size=1.,aob=0.):
  """把一团团花卡片摆到枝头（近处一份、远处一份）"""
  BL=lift(BL,FORK[0],flat) if FORK[0] is not None else BL; flushL(BL,flat); C=np.mean([b_[0] for b_ in BL],0); ymin=min(b_[0][1]-b_[1] for b_ in BL); ymax=max(b_[0][1]+b_[1] for b_ in BL)
  for bb,far in((c,False),(f,True)):
    for (bc,br) in BL:
      for cnt,sz,r0,r1,da,kind in(((2.6,.95,.10,.50,-.08,0),(14,.70,.55,.94,0,0),(8,.60,.86,1.16,.06,1),(14,.68,.95,1.22,.05,2)) if not far else ((2.2,1.75,.1,.5,-.12,0),(4.2,1.30,.6,1.05,.02,1))):
        m=max(2,int(cnt*dens*br*br+.5)); g=np.arange(m)+.5; ph=np.arccos(1-2*g/m); th=np.pi*(1+5**.5)*g+r.random()*6; DD=np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],1)
        for d in DD:
          if d[1]<-.35 and r.random()<(.65 if kind!=2 else .30): continue
          p=bc+d*[br,br*flat,br]*r.uniform(r0,r1); n_=nz(.14*nz(d+[0,.25,0])+.86*nz((p-C)*[1,1.5,1])); hh=np.clip((p[1]-ymin)/(ymax-ymin),0,1); dep=np.clip(np.linalg.norm((p-C)/[R*1.1,H*.38,R*1.1]),0,1); ao=np.clip(.30+aob+.46*hh+.22*dep**1.4+.04*d[1]+da*.6,.34,1)   # 颜色跟着整棵树渐变，不是一团一个色
          u=spr if kind==2 else cells[int(r.integers(len(cells)))]; put(bb,p,size*sz*(r.uniform(.88,1.14) if not far else r.uniform(.75,1.25)),u if r.random()<.5 else(u[2],u[1],u[0],u[3]),n_,ao,np.clip(.12+.76*(.55*r.random()+.45*(1-dep)),0,1),r.random()*.46)
  for q,rd in TWG:                                       # 沿枝条长的花
    n_=len(q); L=np.sum(np.linalg.norm(np.diff(q,axis=0),axis=1)); rr_=np.interp(np.linspace(0,1,40),np.linspace(0,1,len(rd)),rd)
    for k_,tt in enumerate(np.arange(.20,1.,.105/max(L,.3))):
      rb_=np.interp(tt,np.linspace(0,1,40),rr_)
      if rb_>.060 or tt<.32 or r.random()>.50+.8*(tt-.32): continue
      i_=tt*(n_-1); i0=min(int(i_),n_-2); p=q[i0]+(q[i0+1]-q[i0])*(i_-i0)+nz(r.normal(0,1,3))*(rb_+r.uniform(.03,.15))*[1,.8,1]+[0,.02,0]; hh=np.clip((p[1]-ymin)/(ymax-ymin),0,1); dep=np.clip(np.linalg.norm((p-C)/[R*1.1,H*.38,R*1.1]),0,1); ao=np.clip(.34+aob+.34*hh+.26*dep**1.4,.2,1); u=spr if r.random()<.5 else cells[int(r.integers(len(cells)))]; n2=nz(nz((p-C)*[1,1.5,1])+[0,.2,0]); thr=np.clip(.15+.6*r.random(),0,1); a_=r.random()*.46; sz=size*r.uniform(.40,.60)
      put(c,p,sz,u,n2,ao,thr,a_)
      if k_%4==0: put(f,p,sz*1.8,u,n2,ao,thr,a_)
  for p0,d0,r0 in SKT:                                   # 枝条进花处的一圈散花
    e1=nz(np.cross(d0,[.3,.1,1.])); e2=np.cross(d0,e1); n5=6 if r0>.1 else 3
    for k_ in range(n5):
      an=k_*6.283/n5+r.uniform(-.4,.4); p=p0+(e1*np.cos(an)+e2*np.sin(an))*r.uniform(.10,.26)+d0*r.uniform(-.34,.16); hh=np.clip((p[1]-ymin)/(ymax-ymin),0,1); ao=np.clip(.36+aob+.30*hh,.3,1); n2=nz(nz((p-C)*[1,1.5,1])+[0,.1,0]); thr=r.uniform(.15,.6); a_=r.random()*.46; put(c,p,size*r.uniform(.34,.56),spr,n2,ao,thr,a_)
      if k_%2==0: put(f,p,size*r.uniform(.6,.8),spr,n2,ao,thr,a_)
  for p,z_ in TUF:                                       # 老枝干上直接冒出来的一小簇花
    hh=np.clip((p[1]-ymin)/(ymax-ymin),0,1); n2=nz(nz((p-C)*[1,.4,1])+[0,.3,0]); thr=r.uniform(.15,.7); a_=r.random()*.46; put(c,p,size*z_,spr if r.random()<.6 else cells[0],n2,np.clip(.52+aob+.25*hh,.3,1),thr,a_)
    if r.random()<.3: put(f,p,size*z_*1.5,spr,n2,.6,thr,a_)
  TWG.clear()
def limb(t,s0,e,mid,r0,r1,r,n_=7,sides=8,sd=0): q=curve(s0,mid,e,n_); barkL(t,q,r0+(r1-r0)*np.linspace(0,1,n_)**.58,sides,.62,.9,0,.2,seed=sd); return q
def twigs2(t,q,a,r,L,BL,s_,n2=3,up=(.5,1.1)):
  for j in range(n2):
    i=2+j; a2=a+(1 if j%2 else -1)*r.uniform(.55,1.15); d2=np.array([np.cos(a2),0,np.sin(a2)]); s0=q[min(i,len(q)-2)]; e2=s0+d2*r.uniform(.7,1.15)*L+[0,r.uniform(*up),0]; q2=curve(s0-(e2-s0)*.08,s0+(e2-s0)*.5+[0,.2,0],e2,5); barkL(t,q2,[.075,.056,.038,.022,.006],5,.75,.92,.05,.25,seed=j+3); BL.append((e2+[0,.10,0],s_*r.uniform(.8,1.05)))
def yae(seed):
  """八重樱：矮、圆、密，花大而深粉，枝头带一点铜色嫩叶"""
  r=np.random.default_rng(seed); t=B();c=B();f=B(); fork=np.array([.08,1.50,.0]); tp=curve([0,-.4,0],[-.10,.6,.06],fork,8); trunk(t,tp,np.interp(np.linspace(0,1,8),[0,.2,1],[.36,.25,.22]),14,.55,.75,flare=.8,seed=seed); BL=[]; FORK[0]=fork; GAP[0]=1.15; a0=r.random()*6
  for k in range(6): a=a0+k*1.047+r.uniform(-.2,.2); d=np.array([np.cos(a),0,np.sin(a)]); e=d*r.uniform(1.55,2.05)+[0,r.uniform(3.55,4.3),0]; q=limb(t,fork-[0,.1,0],e,fork+(e-fork)*.45+[0,.15,0]+d*.35,.15,.012,r,7,8,k); BL+=[(q[4]+[0,.62,0],.52),(q[5]+d*.1+[0,.3,0],.82),(q[6]+[0,.15,0],.84)]; twigs2(t,q,a,r,.9,BL,.62,2)
  top=fork+[0,3.45,0]; limb(t,fork,top,fork+[.1,1.6,.1],.17,.012,r,6,7,9); BL+=[(top+[0,.1,0],.98),(top+[.7,-.35,.3],.82),(top+[-.6,-.3,-.5],.84),(top+[.0,-.4,-.8],.75),(top+[-.3,-.45,.8],.75)]; fill(c,f,BL,r,YAE[:1],YAE[1],.82,2.5,4.8,.9,1.02); return t.out(),c.out(),f.out()
def yama(seed):
  """山樱：高、直，花白里透一点粉，和红褐色的嫩叶一起长，一层一层，层间透空"""
  r=np.random.default_rng(seed); t=B();c=B();f=B(); H=7.6; tp=np.array([[0,-.4,0],[.03,.6,.02],[.10,1.6,-.02],[.05,2.8,.06],[-.08,4.0,.10],[.02,5.2,.02],[.06,6.3,-.05],[.02,7.1,0]]); bark(t,tp,[.30,.205,.160,.115,.070,.040,.022,.008],13,.55,.85,flare=.8,seed=seed); t.c[-1]=_c5=np.array(t.c[-1]); _c5[:,2]=.5+.5*np.clip((np.asarray(t.p[-1])[:,1]-1.9)/1.3,0,1); BL=[]; FORK[0]=None; a=r.random()*6
  for k in range(9):
    y=2.2+k*.52; a+=2.4+r.uniform(-.3,.3); i=np.interp(y,tp[:,1],np.arange(8)); s0=tp[int(i)]+(tp[min(int(i)+1,7)]-tp[int(i)])*(i%1); L=(2.35-.17*k)*r.uniform(.85,1.1); d=np.array([np.cos(a),0,np.sin(a)]); e=s0+d*L+[0,r.uniform(.55,1.1),0]; q=limb(t,s0,e,s0+d*L*.55+[0,.12,0],.105-.007*k,.010,r,7,7,k); BL+=[(q[4]+[0,.22,0],.58),(q[6]+[0,.12,0],.70*(1-.03*k))]; twigs2(t,q,a,r,.8,BL,.52,2,(.2,.6))
  BL+=[(tp[-1]+[0,.1,0],.62),(tp[-2]+[.35,.1,.2],.55),(tp[-2]+[-.35,.0,-.25],.55)]; fill(c,f,BL,r,YAM[:1],YAM[1],.66,2.4,H,1.0,.98,.06); return t.out(),c.out(),f.out()
def old(seed):
  """老树：树干粗、斜着长，一边低低地伸出去，树冠歪歪的"""
  r=np.random.default_rng(seed); t=B();c=B();f=B(); tp=np.array([[-.55,-.4,0],[-.42,.35,.02],[-.12,1.05,.06],[.30,1.65,.02],[.62,2.15,-.06]]); tp=np.array([[np.interp(x,range(5),tp[:,k]) for k in range(3)] for x in np.linspace(0,4,10)]); trunk(t,tp,np.interp(np.linspace(0,1,10),[0,.15,.6,1],[.58,.40,.34,.32]),16,.5,.75,flare=.9,seed=seed); fork=tp[-1]; BL=[]; FORK[0]=fork; GAP[0]=1.35
  for k,(a,L,h,w) in enumerate(((.15,3.5,1.0,.22),(1.35,2.5,2.2,.17),(-1.15,2.7,1.9,.18),(2.75,2.4,2.7,.17),(-2.45,2.1,2.6,.15))):
    d=np.array([np.cos(a),0,np.sin(a)]); e=fork+d*L+[0,h,0]; q=limb(t,fork-[0,.12,0]-d*.05,e,fork+d*L*.5+[0,h*.75+.35,0],w,.014,r,8,9,k); BL+=[(q[i]+[0,.32,0]+r.normal(0,.08,3),s_) for i,s_ in((4,.62),(5,.84),(6,.92),(7,.88))]; twigs2(t,q,a,r,1.25,BL,.72,3)
  BL+=[(fork+[-.2,2.7,.1],.9),(fork+[.5,2.5,.6],.8),(fork+[.4,2.6,-.6],.8)]; fill(c,f,BL,r,PUF[:2],PUF[2],.60,3.4,4.9,.88,1.05); return t.out(),c.out(),f.out()
def young(seed):
  """小树：根部分出三四根细干，花稀稀的，看得见枝条"""
  r=np.random.default_rng(seed); t=B();c=B();f=B(); BL=[]; FORK[0]=None; a0=r.random()*6
  for k in range(4):
    a=a0+k*1.571+r.uniform(-.3,.3); d=np.array([np.cos(a),0,np.sin(a)]); H=r.uniform(3.3,4.5); e=d*r.uniform(.95,1.5)+[0,H,0]; q=curve(d*.05-[0,.35,0],d*.28+[0,H*.55,0],e,9); barkL(t,q,[.135,.108,.094,.082,.069,.055,.040,.024,.008],9,.6,.9,0,.25,flare=.4,seed=k); BL+=[(q[i]+r.normal(0,.1,3)+[0,.12,0],s_) for i,s_ in((5,.44),(6,.52),(7,.56),(8,.52))]
    for j in range(4): s0=q[3+j]; a2=a+r.uniform(-1.6,1.6); d2=np.array([np.cos(a2),0,np.sin(a2)]); e2=s0+d2*r.uniform(.55,.95)+[0,r.uniform(.35,.8),0]; barkL(t,curve(s0,(s0+e2)/2+[0,.1,0],e2,5),[.045,.036,.027,.017,.005],5,.75,.92,.05,.25,seed=j); BL.append((e2+[0,.05,0],r.uniform(.36,.50)))
  fill(c,f,BL,r,PUF[:2]+YAM[:1],PUF[2],.72,1.9,4.4,1.25,.80,.08); return t.out(),c.out(),f.out()
def shidare(seed):
  """垂枝樱：枝条先往上拱，再一条条垂下来"""
  r=np.random.default_rng(seed); t=B();c=B();f=B(); fork=np.array([.10,2.35,.05]); tp=curve([0,-.4,0],[-.20,1.0,.1],fork,9); trunk(t,tp,np.interp(np.linspace(0,1,9),[0,.2,1],[.36,.25,.20]),14,.55,.8,flare=.85,seed=seed); BL=[]; FORK[0]=None; a0=r.random()*6; ST=[]
  for k in range(9):
    a=a0+k*.698+r.uniform(-.18,.18); d=np.array([np.cos(a),0,np.sin(a)]); L=r.uniform(1.7,2.5); h=r.uniform(4.3,5.2) if k%3 else 5.7; m1=fork+d*L*.35+[0,h-fork[1]+.5,0]; e=fork+d*L+[0,h-fork[1]-.5,0]; q=curve(fork-[0,.1,0],m1,e,9); barkL(t,q,np.linspace(.12,.016,9),7,.65,.9,0,.2,seed=k); BL+=[(q[i]+[0,.16,0],s_) for i,s_ in((4,.52),(6,.56),(8,.48))]
    for i in np.linspace(3.4,8,6):
      p=q[int(i)]+(q[min(int(i)+1,8)]-q[int(i)])*(i%1)
      for j in range(3): ST.append(p+np.array([-d[2],0,d[0]])*r.uniform(-.55,.55)+d*r.uniform(-.1,.35)+[0,-.05,0])
  C=np.array([0,4.6,0]); BL.append((np.array([.05,5.5,0]),.62)); fill(c,f,BL,r,PUF[:2],PUF[2],.55,2.4,5.2,.8,.86)
  UD=Under(c)
  for n_s,p in enumerate(ST):
    if r.random()<.42: continue
    yb=UD.y(p[0],p[2],.6)
    if yb is None: continue
    p=np.array(p); p[1]=min(p[1],yb+.22)
    lo=1.5+3.0*r.random()**1.25; wd=r.uniform(.42,.66); lo=min(lo,p[1]-r.uniform(.5,1.6)); lo=max(lo,1.25); Q,W_,O=strand(np.array(p)+[0,.22,0],lo,wd,(.05,.04),r.random()*6,.16); ao=np.clip(np.linspace(.50,.74,len(Q))+.10*r.random(),0,1); drops(c,Q,W_,ao,O,r)
    if n_s%2==0: Q,W_,O=strand(np.array(p)+[0,.22,0],lo,wd*1.7,(.10,.07),r.random()*6,.16); drops(f,Q,W_,np.linspace(.52,.76,len(Q)),O,r,1.8)
  return t.out(),c.out(),f.out()
ML2={}; 
for k,(sd_,kw) in {'A':(3,dict(limbs=4,lean=.5)),'B':(11,dict(limbs=5,lean=-.35,R=3.45,H=5.3)),'C':(24,dict(limbs=3,lean=.8,H=6.1,R=3.1))}.items(): t,c,f=tree(sd_,**kw); ML2['skt'+k]=t; ML2['sk'+k]=c; ML2['sk'+k+'F']=f
SHT[0]=False
for k,fn,sd_ in(('D',shidare,5),('E',yae,7),('F',yama,9),('G',old,13),('H',young,17)): t,c,f=fn(sd_); ML2['skt'+k]=t; ML2['sk'+k]=c; ML2['sk'+k+'F']=f
from scipy.spatial import cKDTree as KD5
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def comp5(c,rad):
  """花团按距离连成一片一片，只留大片；飘在半空、和树冠不相连的小堆去掉"""
  e=KD5(c).query_pairs(rad,output_type='ndarray'); n=len(c); _,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),directed=False); z=np.bincount(l); return z[l]>=max(8,.22*n)
for k in 'ABCDEFGH':                                     # 去掉孤零零飘在外面的花团
  for q5 in('sk'+k,'sk'+k+'F'):
    o5=ML2[q5]; c5=o5['p'][::4]; h5=o5['c'][::4,3]>.5; nb=np.array([len(x_) for x_ in KD5(c5).query_ball_point(c5,.85 if q5[-1]!='F' else 1.15)]); kp=h5|((nb>=(4 if q5[-1]!='F' else 3))&comp5(c5,.60 if q5[-1]!='F' else .95)); v5=np.repeat(kp,4); m5=np.cumsum(v5)-1; f5=o5['i'][v5[o5['i'][:,0]]]; ML2[q5]=dict(p=o5['p'][v5],n=o5['n'][v5],u=o5['u'][v5],c=o5['c'][v5],i=m5[f5]); print(q5,'去掉',int((~kp).sum()),'剩',int(kp.sum()))
print({k:len(m['i']) for k,m in ML2.items()})
json.dump({'a':LIMB[3],'b':LIMB[11],'c':LIMB[24]},open(OUT+'/limb.json','w'))
# ---- 回声巨树：几股拧在一起的老树干（距离场），拱出去的大枝，一条条垂下来的花帘 ----
from skimage import measure; import fast_simplification as fs
r=np.random.default_rng(77); LB=[]
for k in range(8):                                       # 大枝：从树干分出来，先往外往上拱，再垂下去，像一把撑开的伞
  a=k*.7854+r.uniform(-.13,.13)+.20; d=np.array([np.cos(a),0,np.sin(a)]); w=np.cross(d,[0,1,0]); hi=k%2; L=(8.6,7.0)[hi]*r.uniform(.95,1.06); y0=(4.7,6.0)[hi]+r.uniform(-.3,.3); pk=(10.2,12.3)[hi]+r.uniform(-.3,.4); t=np.linspace(0,1,14); Pq=curve(d*.55+[0,y0,0],d*L*.46+[0,pk+1.5,0],d*L+[0,pk-2.6,0],14); LB.append(Pq+np.outer(np.sin(t*7+k)*.32*t,w))
h_=.115; xs=np.arange(-9.4,9.41,h_); ys=np.arange(-1.0,13.0,h_); G=np.stack(np.meshgrid(xs,ys,xs,indexing='ij'),-1).astype(np.float32); F=np.full(G.shape[:3],9.,np.float32)
def sm(a,b,k): h=np.clip(k-np.abs(a-b),0,None)/k; return np.minimum(a,b)-h*h*k*.25
def cap(a,b,ra,rb,k):
  global F
  a,b=np.asarray(a,np.float32),np.asarray(b,np.float32); m=max(ra,rb)+1.0; lo=np.minimum(a,b)-m; hi=np.maximum(a,b)+m; i=[slice(max(0,int((lo[j]-o)/h_)),max(0,int((hi[j]-o)/h_)+1)) for j,o in enumerate((xs[0],ys[0],xs[0]))]; p=G[i[0],i[1],i[2]]; d=b-a; t=np.clip((p-a)@d/(d@d),0,1); q=np.linalg.norm(p-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t); F[i[0],i[1],i[2]]=sm(F[i[0],i[1],i[2]],q,k)
def path(P,R_,k):
  for j in range(len(P)-1): cap(P[j],P[j+1],R_[j],R_[j+1],k)
for k in range(6):                                       # 六股拧着往上的树干
  t=np.linspace(0,1,12); a=k*1.047+.3+t*1.15; q=(1.28*(1-t)**1.25+.52)*(1+.10*np.sin(t*7+k)); path(np.stack([np.cos(a)*q,-.9+t*7.5,np.sin(a)*q],1),np.linspace(1.02,.24,12)*(1+.12*np.sin(t*9+k*2)),.42)
RT=[]
for k in range(10):                                      # 板根：贴着地面伸出去，越远越细，最后钻进土里
  a=k*.6283+r.uniform(-.14,.14); L=r.uniform(3.0,4.6); t=np.linspace(0,1,10); wb=a+.32*np.sin(t*4+k)*t; q=1.0+L*t; y=1.35*(1-t)**2.6-.28*t; P=np.stack([np.cos(wb)*q,y,np.sin(wb)*q],1); path(P,np.linspace(.62,.13,10),.5); RT.append(P)
  if k%2==0: a2=wb[5]+.5; P2=np.stack([P[5,0]+np.cos(a2)*t*1.6,P[5,1]*(1-t)-.22*t,P[5,2]+np.sin(a2)*t*1.6],1); path(P2,np.linspace(.26,.09,10),.25)
for (x_,z_) in((-6.2,3.8),(0,5.1),(6.2,3.8)):               # 舞台边上那三条大根（位置和灰盒的碰撞一致）
  t=np.linspace(0,1,11); e=np.array([x_,0,z_]); L_=np.linalg.norm(e); d=e/L_; w_=np.cross([0,1,0],d); q=1.2+(L_-1.2+.35)*t; P=np.outer(q,d)+np.outer(.16*np.sin(t*7+x_),w_); P[:,1]=.95*(1-t)**2.2+.06-.10*t**3+.05*np.sin(t*9+x_); path(P,.60-.20*t-.08*t**4,.45)
lr5=lambda t:.045+.085*np.clip(1-t,0,1)+.44*np.clip(1-np.asarray(t)/.42,0,1)**1.7     # 大枝粗细：出树干很快收细，碰到花的时候只剩胳膊粗
TL=[]                                                    # 大枝细下去以后改用管子接着做（距离场的格子太粗，做不出细枝）
for k5,P in enumerate(LB):
  D_=np.stack([np.interp(np.linspace(0,12,30),range(14),P[:,j]) for j in range(3)],1); _q=np.hypot(D_[:,0],D_[:,2]); ic5=int(np.append(np.where((np.arange(30)>5)&((_q>6.6)|(D_[:,1]>11.4)))[0],29)[0]); tt5=np.linspace(0,1,30); is5=int(np.where(lr5(tt5)<.185)[0][0]); is5=min(is5,ic5-4); R5=lr5(tt5).copy(); R5[is5+1:]=.11; path(D_[:is5+2],R5[:is5+2],.24)
  m5=ic5+1-(is5-2); x5=np.linspace(0,1,m5); w5=np.stack([np.sin(x5*9+k5),.6*np.sin(x5*13+k5*2),np.cos(x5*8+k5*3)],1)*(.10*np.sin(x5*np.pi))[:,None]; Pt=D_[is5-2:ic5+1]+w5; Rt=.022+.165*(1-x5)**1.25; TL.append((Pt,Rt,10))
  for i5,sg in((3,1 if k5%2 else -1),(6,-1 if k5%2 else 1)):                             # 每根大枝再分两次叉
    i6=min(is5+i5-3,len(D_)-3); s5=Pt[min(i6-is5+2,len(Pt)-2)]; r6=Rt[min(i6-is5+2,len(Pt)-2)]*.72; a5=np.arctan2(P[-1][2],P[-1][0])+sg*r.uniform(.45,.85); e5=s5+np.array([np.cos(a5)*2.0,1.9-.10*i5,np.sin(a5)*2.0]); q5=curve(s5-(e5-s5)*.03,s5+(e5-s5)*[.35,.62,.35],e5,9); q5=q5+np.outer(np.sin(np.linspace(0,8,9)+k5)*.06*np.sin(np.linspace(0,np.pi,9)),[1,.3,-1]); TL.append((q5,r6*(1-np.linspace(0,1,9))**.95+.014,7))
    for u6 in (.35,.62): c6=q5[int(u6*8)]; a6=a5+r.choice([-1,1])*r.uniform(.5,1.1); e6=c6+np.array([np.cos(a6)*1.1,r.uniform(.7,1.2),np.sin(a6)*1.1]); TL.append((curve(c6,(c6+e6)/2+[0,.12,0],e6,6),np.linspace(r6*.42,.008,6),5))
for a,y,q,s in((.4,2.6,1.7,.55),(2.2,3.6,1.45,.48),(3.5,1.9,1.9,.6),(4.6,4.4,1.3,.42),(5.6,3.1,1.6,.5)): c_=[np.cos(a)*q,y,np.sin(a)*q]; cap(c_,np.array(c_)+[.05,.1,0],s,s*.8,.35)   # 树瘤
an=np.arctan2(G[...,2],G[...,0]); F+=.045*np.sin(an*17+G[...,1]*1.1+2*np.sin(G[...,1]*.8+an*3))*np.clip(1-(np.hypot(G[...,0],G[...,2])-3.4)/1.5,0,1)   # 顺着树干拧的沟
v,fa,_,_=measure.marching_cubes(F,0.,spacing=(h_,h_,h_)); v=v+[xs[0],ys[0],xs[0]]; v,fa=fs.simplify(v.astype(np.float32),fa[:,::-1].astype(np.int32),target_count=15000); _fc=v[fa].mean(1); _fr=np.hypot(_fc[:,0],_fc[:,2]); keep=(v[fa][:,:,1].max(1)>-.75)&~((_fc[:,1]>4.)&((_fr>7.)|(_fc[:,1]>11.8)));   # 藏在花云深处的那一段大枝不要，免得从花缝里冒出一个个枝头
fa=fa[keep]
def normals(v,f): fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); n=np.zeros_like(v); [np.add.at(n,f[:,j],fn) for j in range(3)]; return nz(n)
nn=normals(v,fa); ctr=v*[1,0,1]; 
if np.mean(np.sum(nn*ctr,1))<0: fa=fa[:,::-1]; nn=-nn
from scipy.interpolate import RegularGridInterpolator as RGI
I_=RGI((xs,ys,xs),F,bounds_error=False,fill_value=2.); ao=np.zeros(len(v)); [ao.__iadd__(np.clip(I_(v+nn*s_)/s_,0,1)*w) for s_,w in((.12,.25),(.3,.35),(.7,.4))]; ao=np.clip(.28+.80*ao,0,1)*np.clip(.55+v[:,1]*.35,.45,1)
us=np.unique(fa); mp=-np.ones(len(v),int); mp[us]=np.arange(len(us)); ML2['bigT']=dict(p=v[us],n=nn[us],u=np.zeros((len(us),2)),c=np.stack([ao[us],0*ao[us],.5+.5*np.clip((v[us][:,1]-(10.2-3.2*np.clip((np.hypot(v[us][:,0],v[us][:,2])-3.4)/2.6,0,1))+2.6)/3.2,0,1),0*ao[us]+1],1),i=mp[fa]); print('树干',len(fa),'面',len(us),'点',v.min(0),v.max(0))
_b5=B()
for q_,r_,n_ in TL: tube(_b5,q_,r_,n_,(0,0,1,1),wind=np.zeros(len(q_)),ao=np.linspace(.86,.96,len(q_)))
_o5=_b5.out(); _p=np.asarray(_o5['p']); _c=np.array(_o5['c']); _c[:,1]=0; _c[:,2]=.5+.5*np.clip((_p[:,1]-(10.2-3.2*np.clip((np.hypot(_p[:,0],_p[:,2])-3.4)/2.6,0,1))+2.6)/3.2,0,1); _c[:,3]=1; _m=ML2['bigT']; _n0=len(_m['p']); ML2['bigT']=dict(p=np.concatenate([_m['p'],_p]),n=np.concatenate([_m['n'],_o5['n']]),u=np.concatenate([_m['u'],_o5['u']]),c=np.concatenate([_m['c'],_c]),i=np.concatenate([_m['i'],np.asarray(_o5['i'])+_n0])); print('大枝管子',len(TL),'根',len(_o5['i']),'面')
tb=B(); bc=B(); BT=np.array([0,9.5,0])
for k,P in enumerate(LB):                                # 大枝末梢、小枝
  bark(tb,P[11:],np.linspace(.17,.012,len(P)-11),6,.8,.95,0,.15,seed=k)
  for j in range(5):
    i=5+j*1.7; s0=P[int(i)]; a=np.arctan2(P[-1][2],P[-1][0])+(1 if j%2 else -1)*r.uniform(.55,1.2); e=s0+np.array([np.cos(a),0,np.sin(a)])*r.uniform(1.4,2.6)+[0,r.uniform(.0,.9),0]; q=curve(s0,(s0+e)/2+[0,.55,0],e,5); bark(tb,np.vstack([s0-(q[1]-s0)*.5,q]),[.14,.12,.09,.06,.035,.008],5,.8,.95,.05,.25,seed=j); LB[k]=P; RT.append(q)
twigs=[q for q in RT if len(q)==5]; ML2['bigB']=tb.out(); ML2['bigB']['c']=np.array(ML2['bigB']['c']); ML2['bigB']['c'][:,2]=.97
def dome(p): return nz(.8*nz((p-[0,7.5,0])*[1,1.25,1])+[0,.25,0])
for P in LB:                                             # 枝头上面的花云
  for t in np.linspace(.36,1,11):
    c0=P[int(t*12)]+[0,.12,0]
    for j in range(21): kd=int(r.integers(4)); p=c0+r.normal(0,1,3)*([.9,.40,.9] if kd else [1.25,.62,1.25])+[0,.50,0]; dep=np.clip(np.hypot(p[0],p[2])/8.5,0,1); put(bc,p,r.uniform(1.0,1.25) if kd==1 else r.uniform(.72,.98),PUF[int(r.integers(2)) if kd else 2],dome(p),np.clip(.42+.30*dep+.045*(p[1]-9),.25,1),np.clip(.10+.35*r.random()+.2*(1-dep),0,1),r.random()*.46)
for q in twigs:
  for t in(2,3,4):
    for j in range(7): p=q[t]+r.normal(0,1,3)*[.5,.3,.5]+[0,.25,0]; put(bc,p,r.uniform(.80,1.1),PUF[int(r.integers(3))],dome(p),np.clip(.45+.05*(p[1]-8.5),.3,.95),r.uniform(.1,.55),r.random()*.46)
top=np.array([0,13.0,0]); [put(bc,p,r.uniform(1.0,1.3),PUF[int(r.integers(3))],dome(p),np.clip(.55+.10*(p[1]-11.5),.35,1),r.uniform(.05,.5),r.random()*.46) for p in (top+r.normal(0,1,(300,3))*[2.4,1.05,2.4]-[0,.5,0])]
for k in range(46):                                      # 树干顶上、几根大枝分开的地方：花挤在一起，不露出劈开的木桩
  a=r.random()*6.283; q_=r.uniform(1.1,2.9); put(bc,[np.cos(a)*q_,8.5+.55*q_+r.normal(0,.35),np.sin(a)*q_],r.uniform(1.0,1.7),PUF[int(r.integers(3))],dome(np.array([np.cos(a)*q_,9.,np.sin(a)*q_])),np.clip(.34+.10*q_,.3,.7),r.uniform(.1,.5),r.random()*.46)
for P in LB:
  for t in np.linspace(.16,.62,12):                     # 大枝从树干出来、往上拱的那一段正面也盖住，不从花缝里露一小截
    c0=P[int(t*13)]; q_=np.hypot(c0[0],c0[2])
    if c0[1]>8.6:
      for j in range(5): d_=nz(np.array([c0[0],-1.2,c0[2]])/max(q_,.3)); p=c0+d_*r.uniform(.45,.75)+r.normal(0,1,3)*[.30,.20,.30]; put(bc,p,r.uniform(.8,1.2),PUF[int(r.integers(2))],dome(p),r.uniform(.42,.62),r.uniform(.1,.5),r.random()*.46)
  for t in np.linspace(.30,.80,9):
    c0=P[0]+(P[-1]-P[0])*0+P[int(t*13)]; q_=np.hypot(c0[0],c0[2])
    if 2.4<q_<7.4 and c0[1]<11:
      for j in range(5): p=c0+r.normal(0,1,3)*[.45,.30,.45]-[0,.10,0]; put(bc,p,r.uniform(.7,1.15),PUF[int(r.integers(3))],dome(p),np.clip(.40+.03*(p[1]-7),.3,.7),r.uniform(.1,.5),r.random()*.46)
for P in LB:                                             # 树冠里的大枝很粗，花要长在枝条外面一圈，不然会从花缝里露出一大块木头
  for tt in np.linspace(.05,.86,30):
    c0=P[int(tt*13)]+(P[min(int(tt*13)+1,13)]-P[int(tt*13)])*(tt*13%1); r5=np.hypot(c0[0],c0[2]); th5=8.9-2.5*np.clip((r5-4.8)/1.4,0,1); rb5=float(lr5(tt))
    if c0[1]<th5+.75: continue
    for j in range(9): d5=nz(r.normal(0,1,3)*[1,.8,1]+[0,.10,0]); p=c0+d5*(rb5+r.uniform(.12,.42)); put(bc,p,r.uniform(.78,1.05),PUF[int(r.integers(3))],dome(p),np.clip(.46+.05*(p[1]-8),.4,.8),r.uniform(.05,.4),r.random()*.46)
_sv=v[us]; _sn=nn[us] if len(nn)==len(v) else None; _ix=np.where((_sv[:,1]>6.6)&(_sv[:,1]<10.4)&(np.hypot(_sv[:,0],_sv[:,2])<4.8))[0]
for i_ in r.choice(_ix,120,replace=False):              # 老干上直接冒出来的小花簇：越往上越多
  if r.random()>.55*np.clip((_sv[i_][1]-8.7)/1.4,0,1): continue
  p=_sv[i_]+_sn[i_]*r.uniform(.04,.16); put(bc,p,r.uniform(.34,.60),PUF[2],nz(_sn[i_]+[0,.3,0]),.60,r.uniform(.05,.5),.459)
for P in LB:                                             # 大枝钻进花冠的那一段：枝上先稀后密地贴着花，切口不是齐的一刀
  for tt in np.linspace(.12,.66,34):
    x5=tt*13; c0=P[int(x5)]+(P[min(int(x5)+1,13)]-P[int(x5)])*(x5%1); rr5=np.hypot(c0[0],c0[2]); yc=10.9-.62*max(rr5-2.2,0) if rr5<4. else 9.4; k5=np.clip((c0[1]-yc+.7)/.9,0,1)
    for j in range(5):
      if r.random()>k5*.75: continue
      d5=nz(r.normal(0,1,3)*[1,.7,1]); p=c0+d5*(float(lr5(tt))*1.05+r.uniform(.03,.16)); put(bc,p,r.uniform(.42,.78),PUF[int(r.integers(3))],dome(p),np.clip(.50+.04*(p[1]-8),.45,.7),r.uniform(.05,.5),.459)
nst=0                                                  # 花帘：十二组，每组绕着一个中心，中间长两边短；组和组之间透得过光；正南两组收高，露出树干和大枝
tips=[P[int(i_)]+(P[min(int(i_)+1,13)]-P[int(i_)])*(i_%1) for P in LB for i_ in(9.6,11.4,13.)]+[q[-1] for q in twigs]+[q[3] for q in twigs]
tips=np.array([p for p in tips if np.hypot(p[0],p[2])>4.0])
_U=Under(bc)
for g_ in range(12):
  a=g_*.5236+r.uniform(-.20,.20)+.262; south=np.clip((np.sin(a)-.55)/.35,0,1); rg=r.uniform(6.2,7.6); c0=np.array([np.cos(a)*rg,0,np.sin(a)*rg]); low=r.uniform(1.9,3.4)*(1-south)+r.uniform(5.6,6.6)*south; nn=int(r.integers(7,11)*(1-.40*south)); vr=r.uniform(.6,1.)
  for j in range(nn):
    o=r.normal(0,.50*vr+.12,2); p2=c0+[o[0],0,o[1]]; k=int(np.argmin(np.hypot(tips[:,0]-p2[0],tips[:,2]-p2[2]))); p=tips[k]+r.normal(0,.12,3)*[1,0,1]; p[[0,2]]=p[[0,2]]*.72+p2[[0,2]]*.28; ed_=np.hypot(*o)/1.2; lo=low+ed_*r.uniform(1.2,2.8)+r.random()**2*3.2; yb=_U.y(p[0],p[2],.8)
    if yb is None or yb>10.1: continue
    p=np.array(p); p[1]=min(p[1],yb+.30); L=p[1]-lo
    if L<1.2 or (abs(p[0])<3.0 and p[2]>0): continue
    rad=np.hypot(p[0],p[2]); wd=r.uniform(.62,1.02); [put(bc,p+r.normal(0,1,3)*[.22,.10,.22]+[0,.10,0],r.uniform(.62,.86),PUF[int(r.integers(3))],dome(p),.58,r.uniform(.05,.35),r.random()*.46) for _ in range(3)]; nst+=1; bw=r.normal(0,.30,2); ph_=r.random()*6
    if r.random()<.22: continue
    Q,W_,O=strand(np.array(p)+[0,.35,0],lo,wd,(.05*L/4+abs(bw[0])*.25,.04*L/4+abs(bw[1])*.25),ph_); drops(bc,Q,W_,np.clip(.46+.24*np.clip(rad/8,0,1)+np.linspace(0,.12,len(Q))-.08*(1-ed_),.36,1),np.clip(O,.3,.9),r,1.55)
_o=bc.out(); _c=_o['p'][::4]; _s=_o['c'][::4,1]*4; _h=_o['c'][::4,3]>.5; from scipy.spatial import cKDTree as KD_
_nb=np.array([len(x_) for x_ in KD_(_c).query_ball_point(_c,1.05)]); _kp=_h|(_nb>=7); _kp&=_h|comp5(_c,.75); _rr=np.hypot(_c[:,0],_c[:,2]); _kp&=_h|~((np.abs(_o['c'][::4,3]-.459)>1e-6)&(_rr<4.8)&(_c[:,1]<10.9-.62*np.maximum(_rr-2.2,0)));   # 树冠底下中间留空：看得见几根大枝往外撑开
print('去掉飘在外面的花团',int((~_kp).sum())); _v=np.repeat(_kp,4); _m=np.cumsum(_v)-1; _f=_o['i'][_v[_o['i'][:,0]]]; ML2['bigC']=dict(p=_o['p'][_v],n=_o['n'][_v],u=_o['u'][_v],c=_o['c'][_v],i=_m[_f]); print('花帘',nst,'条')
for k,m in ML2.items():                                  # 没有朝向的点（太小的三角面）给一个朝上的，不然着色器算出非法数值，泛光一扩散整个画面变黑
  bad=~(np.linalg.norm(np.nan_to_num(m['n']),axis=1)>.5)
  if bad.any(): m['n']=np.array(m['n']); m['n'][bad]=[0,1,0]; print(k,'补朝向',int(bad.sum()))
hd={}; bl=[]; off=0
for k,m in ML2.items():
  p=m['p'].astype('<f4').tobytes(); n_=np.concatenate([np.clip(np.round(m['n']*127),-127,127),np.zeros((len(m['p']),1))],1).astype('i1').tobytes(); u=np.clip(np.round(m['u']*65535),0,65535).astype('<u2').tobytes(); c=np.clip(np.round(m['c']*255),0,255).astype('u1').tobytes(); i=m['i'].astype('<u2').tobytes(); i+=b'\0'*(-len(i)%4); q=p+n_+u+c+i; hd[k]=[off,len(m['p']),len(m['i'])*3]; bl.append(q); off+=len(q); print(k,len(m['i']),'tris',len(m['p']),'v',np.round(m['p'].min(0),1),np.round(m['p'].max(0),1))
j=json.dumps(hd).encode(); j+=b' '*(-len(j)%4); open(OUT+'/sak5.bin','wb').write(struct.pack('<I',len(j))+j+b''.join(bl)); print('sak5.bin',off//1024,'KB')
