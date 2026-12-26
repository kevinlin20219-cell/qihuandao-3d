"""第四章植物图集：Blender 里一片片真叶子、真花瓣堆成叶丛，Cycles 打光俯拍。
python3 atlas.py [只做哪几格,逗号分开]  → $BL/<格名>.png（1024 一格，竖条藤是 1024×2048）；paste.py 再贴进 leaf4.png"""
import sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bl4 import *
BL=os.environ.get('BL','/home/claude/w4n/bl'); os.makedirs(BL,exist_ok=True); SEL=set(sys.argv[1].split(',')) if len(sys.argv)>1 else None
OBO=lambda t:np.sin(np.pi*np.clip(t*.90+.05,0,1)**.95)**.80            # 椭圆叶
OVA=lambda t:np.sin(np.pi*np.clip(t*.93+.05,0,1)**.70)**.85            # 下宽上尖
def rnd(r,c,k=.10): c=hexc(c) if isinstance(c,str) else np.asarray(c); return np.clip(c*(1+r.normal(0,k))+r.normal(0,.012,3),0,1)
def rosette(m,r,o,n,L,W,cols,cnt=9,tilt=.55,prof=OVA,fold=.32,curl=.35,tips=None,vein=6,up=None,edge=None,rib=None,wave=.02):
  """一根小枝头上的一簇叶子：外圈长、里圈短，朝外撒开；越靠下的越暗"""
  n=nz(n); a=nz(np.cross(n,V(.31,.17,.9))); b=np.cross(n,a); ph=r.random()*6.28
  for k in range(cnt):
    t=k/cnt; th=ph+k*2.399; el=tilt*(1-t*.75)+r.normal(0,.07); d=nz((a*np.cos(th)+b*np.sin(th))*np.cos(el*.0+(1-t)*.35)+n*(.25+t*.9)*(.6+.3*r.random())+(V(0,-.22,0) if up is None else up)); l=L*(1.08-.42*t)*r.uniform(.86,1.12); c=cols[int(r.integers(len(cols)))]
    leaf(m,o+d*l*.06,d,nz(n+d*-.2+r.normal(0,.14,3)),l,W*(1.05-.35*t)*r.uniform(.9,1.1),rnd(r,c)*(.90+.16*t),rib=rib,prof=prof,fold=fold,curl=curl*r.uniform(.6,1.3),vein=vein,vk=.055,na=23,tip=None if tips is None else rnd(r,tips),wave=wave,edge=edge,rs=r)
def clump(seed,L,W,cols,rose=17,cnt=9,R=.36,dome=.26,sq=(1.,.92),twig='#5a4330',tips=None,shape=None,fill=60,**kw):
  """一大团：里层铺一层暗叶子打底，外面十几簇叶子堆成小山；轮廓由一簇簇叶尖组成"""
  r=np.random.default_rng(seed); m=M(); C=V(.5,.5,0); pts=[]
  for k in range(400):
    if len(pts)>=rose: break
    th=r.random()*6.283; q=np.sqrt(r.random()); sh=1. if shape is None else shape(th); p=V(np.cos(th)*q*R*sq[0]*sh,np.sin(th)*q*R*sq[1]*sh)
    if all(np.hypot(*(p-s_))>R*.36 for s_ in pts): pts.append(p)
  for _ in range(fill):
    th=r.random()*6.283; q=np.sqrt(r.random())*.86; sh=1. if shape is None else shape(th); o=C+V(np.cos(th)*q*R*sq[0]*sh,np.sin(th)*q*R*sq[1]*sh,-.08+.10*(1-q)); d=nz(V(np.cos(th)+r.normal(0,.6),np.sin(th)+r.normal(0,.6),-.1)); leaf(m,o,d,V(r.normal(0,.3),r.normal(0,.3),1),L*r.uniform(.8,1.05),W*r.uniform(.9,1.1),rnd(r,cols[0])*.72,prof=kw.get('prof',OVA),fold=.2,curl=.2,na=8,nb=5)
  for p in sorted(pts,key=lambda p:np.hypot(*p),reverse=True):
    q=np.hypot(p[0]/sq[0],p[1]/sq[1])/R; z=dome*np.sqrt(max(0,1-q*q*.85)); o=C+V(p[0],p[1],z); n=nz(V(p[0]*1.7,p[1]*1.7+.10,.55+.5*(1-q))); stick(m,[C+V(p[0]*.5,p[1]*.5,-.05),o-n*.03],[.007,.004],hexc(twig),5); rosette(m,r,o,n,L*r.uniform(.92,1.12),W,cols,cnt+int(r.integers(-1,2)),tips=tips,**kw)
  return m,pts,r
def render(name,m,mt=None,res=(1024,1024),scale=1.,center=(.5,.5),**kw):
  sc=scene(res,scale,center,**kw); obj(m,mt or material()); im=shoot(f'{BL}/{name}.png'); print(name,'三角面',sum(len(f)*2 for f in m.f),'覆盖',round(float((im[...,3]>128).mean()),2),flush=True)
want=lambda n:SEL is None or n in SEL
# ---- 阔叶树两团 ----
OAK=['#4c8a34','#5a9a3a','#6bab42','#437c33']
if want('oak0'): reset(); m,_,_=clump(11,.150,.082,OAK,rose=19,cnt=9,R=.365,shape=lambda t:1+.10*np.sin(t*3+.6),tips='#8cc552',wave=.03); render('oak0',m)
if want('oak1'):                                                          # 这一格改成藤叶：十几片大大的心形叶，一片片朝外、朝下搭着，边缘看得见单片叶子
  reset(); r=np.random.default_rng(23); m=M(); hp=lambda q:np.sin(np.pi*np.clip(q*.90+.09,0,1)**.60)**.78; pal=['#3f7a30','#4f8f38','#62a343','#79b850']
  for lay,(n_,q0,q1,L0,z) in enumerate(((9,.17,.27,.25,-.05),(8,.08,.20,.23,.05),(5,.0,.10,.20,.13))):
    for k in range(n_):
      th=k*2*np.pi/n_+lay*.5+r.normal(0,.14); q=r.uniform(q0,q1); o=V(.5+np.cos(th)*q*.95,.5+np.sin(th)*q*.95,z+r.uniform(-.015,.015)); d=nz(V(np.cos(th)+r.normal(0,.25),np.sin(th)*.8-.35+r.normal(0,.2),-.10)); l=L0*r.uniform(.78,1.10); stick(m,[o-V(np.cos(th),np.sin(th),0)*.05-V(0,0,.03),o],[.006,.004],hexc('#8a9a50'),5); leaf(m,o,d,V(np.cos(th)*.35+r.normal(0,.15),np.sin(th)*.35+.25,1),l,l*.92,rnd(r,pal[min(3,lay+int(r.integers(2)))],.06),prof=hp,fold=.26,curl=.34,vein=5,vk=.07,tip=rnd(r,'#93cc62'),na=23,nb=13,rib=hexc('#b8d98a'))
  render('oak1',m)
# ---- 灌木 ----
if want('bush'): reset(); m,_,_=clump(31,.112,.070,['#3f7a33','#4a8838','#5a9840','#376e31'],rose=24,cnt=8,R=.345,sq=(1.05,.86),tips='#79b44c',prof=OBO,fill=80); render('bush',m)
# ---- 开白花的灌木、樱花 ----
def flower(m,r,o,n,R,col,tip,core='#f2c04a',np_=5,notch=.12,cup=.30,stam=7):
  n=nz(n); a=nz(np.cross(n,V(.2,.4,.9))); b=np.cross(n,a); ph=r.random()*6.28
  for k in range(np_):
    th=ph+k*2*np.pi/np_+r.normal(0,.05); d=a*np.cos(th)+b*np.sin(th); t=np.linspace(0,1,9); u=np.linspace(-1,1,9); T,U=np.meshgrid(t,u,indexing='ij'); w=R*(.60 if np_<=5 else .44)*np.sin(np.pi*np.clip(T*.80+.10,0,1))**.75; q=np.cross(n,d); ln=R*T*(1-notch*(1-np.abs(U)**.7*1.0)*(T>.86)*((T-.86)/.14))
    P=o+d*ln[...,None]+q*(w*U)[...,None]+n*(R*(cup*T**1.4-.30*T**3+.12*U**2*T))[...,None]; k_=ss(.05,.85,T)[...,None]; c=np.asarray(col)*(1-k_)+np.asarray(tip)*k_; c=c*(1-.10*ss(.55,.95,np.cos(U*9)*.5+.5)*(1-T))[...,None]; m.grid(P,np.clip(c*r.uniform(.95,1.04),0,1))
  ball(m,o+n*R*.08,R*.13,hexc(core),8,5)
  for k in range(stam): th=ph+k*2.4; d=nz(a*np.cos(th)+b*np.sin(th)+n*1.1); stick(m,[o+n*R*.05,o+d*R*.34],[R*.012,R*.010],np.asarray(col)*.95,4); ball(m,o+d*R*.35,R*.040,hexc(core),6,4)
if want('fbush'):
  reset(); m,pts,r=clump(41,.112,.068,['#3f7a33','#4a8838','#5a9840','#376e31'],rose=22,cnt=8,R=.335,sq=(1.02,.90),tips='#74ad4a',prof=OBO,fill=80)
  for k in range(30):
    th=r.random()*6.283; q=np.sqrt(r.random())*.98; z=.26*np.sqrt(max(0,1-q*q*.8))+.075; p=V(np.cos(th)*q*.335,np.sin(th)*q*.30); flower(m,r,V(.5+p[0],.5+p[1],z),V(p[0]*1.8+r.normal(0,.16),p[1]*1.8+r.normal(0,.16),.9),r.uniform(.034,.046),hexc('#ffe9ee'),hexc('#ffffff'))
  render('fbush',m)
def blossom(seed,R=.36,N=215,name='cherry',pal=(('#e986ad','#f9bfd3'),('#f3a6c3','#ffd6e2'),('#f7bcd2','#ffe9ef'),('#df7ba4','#f5b1ca')),fr=(.036,.050),shape=None,leaves=('#6f9a44','#9a6a4a')):
  """一大捧花：先一层暗粉打底，再一球一球地堆花；球和球之间露暗缝，轮廓是一朵朵花瓣"""
  r=np.random.default_rng(seed); m=M(); B=[]
  for k in range(200):
    if len(B)>=13: break
    th=r.random()*6.283; q=np.sqrt(r.random())*.72; sh=1. if shape is None else shape(th); p=V(np.cos(th)*q*R*sh,np.sin(th)*q*R*sh)
    if all(np.hypot(*(p-b[:2]))>R*.30 for b in B): B.append(V(*p,.20*np.sqrt(max(0,1-q*q)),r.uniform(.105,.145)))
  for x,y,z,s in B:
    ball(m,V(.5+x,.5+y,z-.02),s*.80,hexc('#d47a9f'),16,10)
    for k in range(int(N/6.0)):
      g=(k+.5)/(N/6.0); ph=np.arccos(1-1.55*g); th=k*2.399+r.random()*.5; d=V(np.sin(ph)*np.cos(th),np.sin(ph)*np.sin(th),np.cos(ph)); c0,c1=pal[int(r.integers(len(pal)))]; f=.92+.10*d[1]; flower(m,r,V(.5+x,.5+y,z)+d*s*r.uniform(.90,1.02),nz(d+r.normal(0,.20,3)),r.uniform(*fr),hexc(c0)*f,np.clip(hexc(c1)*f,0,1),core='#f0b660',stam=4,cup=.22)
  for k in range(16): x,y,z,s=B[int(r.integers(len(B)))]; th=r.random()*6.283; d=V(np.cos(th),np.sin(th),.1); leaf(m,V(.5+x,.5+y,z)+d*s*.8,d,V(0,0,1),.075,.030,rnd(r,leaves[k%2]),fold=.4,curl=.5)
  render(name,m,material(trans=.30,rough=.7,spec=.12))
if want('cherry'): reset(); blossom(51,N=112,fr=(.060,.082),shape=lambda t:1.06+.10*np.sin(t*3+1.))   # 花朵画大一点：树上看得出一朵朵花，不会糊成纸团
# ---- 彩叶 ----
if want('croton'):
  reset(); r0=np.random.default_rng(61); m=M(); P=[]
  for k in range(300):
    th=r0.random()*6.283; q=np.sqrt(r0.random()); p=V(np.cos(th)*q*.33,np.sin(th)*q*.33)
    if len(P)<13 and all(np.hypot(*(p-s_))>.13 for s_ in P): P.append(p)
  for p in sorted(P,key=lambda p:np.hypot(*p),reverse=True):
    q=np.hypot(*p)/.33; o=V(.5+p[0],.5+p[1],.24*np.sqrt(max(0,1-q*q*.85))); n=nz(V(p[0]*1.9,p[1]*1.9+.1,.75)); c=[['#a82f58','#c9425f','#8c2f6c'],['#b0406a','#d06a3a','#8a3470'],['#5b8a3a','#a83a5c','#cf8a3a']][int(r0.integers(3))]; rosette(m,r0,o,n,.185,.062,c,11,prof=OBO,fold=.35,curl=.45,rib=hexc('#f0cf5a'),edge=hexc('#9fb84a'),vein=7,wave=.05)
  render('croton',m)
# ---- 云杉枝：一根主枝，两边一根根小枝，小枝上密密的短针 ----
if want('spruce'):
  reset(); r=np.random.default_rng(71); m=M(); prof=lambda s:np.interp(s,[0,.08,.25,.55,.85,1],[.20,.62,1.,.86,.40,.12])
  ax=lambda s:V(.012+s*.93,.5+.010*np.sin(s*5),.05-.05*s*s); stick(m,[ax(s) for s in np.linspace(0,.98,14)],np.linspace(.013,.004,14),hexc('#6a4a34'),6)
  def needles(P,k0,k1,ln,dens):
    P=np.asarray(P); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); n=int(L[-1]*dens)
    for j in range(n):
      t=(j+r.random())/n; o=V(*[np.interp(t*L[-1],L,P[:,i]) for i in range(3)]); d=nz(V(*[np.interp(min(1,t+.05)*L[-1],L,P[:,i])-np.interp(max(0,t-.05)*L[-1],L,P[:,i]) for i in range(3)])); a=nz(np.cross(d,V(0,0,1))); b=np.cross(a,d); th=r.uniform(-.35,3.5); e=nz(d*r.uniform(.75,1.2)+a*np.cos(th)+b*np.sin(th)*.75); l=ln*r.uniform(.75,1.15)*(1-.45*t**3); w=.0034; s=nz(np.cross(e,V(r.normal(0,.3),r.normal(0,.3),1)))*w; c=hexc('#35683f')*(1-t*.75)+hexc('#7fb06a')*(t*.75); c=np.clip(c*r.uniform(.80,1.22),0,1); m.add([o-s,o+s,o+e*l*.7+s*.8,o+e*l,o+e*l*.7-s*.8],np.stack([c*.72,c*.72,c,c*1.25,c]),[[0,1,2],[0,2,4],[2,3,4]])
  N=19
  for k in range(N):
    for sg in(-1,1):
      s=.035+.93*(k+r.uniform(.2,.8))/N; L=.44*prof(s)*r.uniform(.84,1.10); an=np.deg2rad(np.interp(s,[0,1],[62,24])+r.uniform(-6,6)); o=ax(s); d=V(np.cos(an),sg*np.sin(an),0); Q=[o+d*L*t+V(L*.12*t*t,0,.045*np.sin(t*2.6)-.10*L*t*t+(k%2)*.012) for t in np.linspace(0,1,7)]; stick(m,Q,np.linspace(.0050,.0018,7),hexc('#7a5a3e'),4); needles(Q,0,1,.036,330)
      for q in(.42,.68):
        if L>.20: j=int(q*6); d2=nz(V(np.cos(an-.55),sg*np.sin(an-.55),0)); l2=L*(.36-.14*q); Q2=[Q[j]+d2*l2*t+V(0,0,-.05*l2*t*t) for t in np.linspace(0,1,4)]; needles(Q2,0,1,.030,330)
  needles([ax(s) for s in np.linspace(.03,.98,12)],0,1,.036,240)
  render('spruce',m,material(trans=.15,rough=.7,spec=.15))
# ---- 垂藤：八根，两格高（uv 每根占 1/8 宽） ----
if want('vine'):
  reset(); r=np.random.default_rng(81); m=M(); LN=[1.96,1.32,1.86,1.96,1.18,1.74,1.56,1.94]
  for k in range(8):                                                       # 三种藤：0 1 4 心形大叶、疏；2 5 细圆小叶；3 6 7 长叶。叶子一段密一段疏，不再像编好的辫子
    ty=(0,0,1,2,0,1,2,2)[k]; x0=(k+.5)/8; L=LN[k]; P=[V(x0+.016*np.sin(t*L*3.4+k*1.7)*(1-.5*t)+.005*np.sin(t*L*11+k),1.995-t*L,.02*np.sin(t*7+k)) for t in np.linspace(0,1,80)]; stick(m,P,np.linspace(.0095,.0045,80),hexc(['#7d8f45','#8a7a4a','#6d8a3c'][ty]),5); t=.004; j=0; A_=np.array(P); T_=np.linspace(0,1,80)
    while t<1.:
      j+=1; gap=[.050,.024,.036][ty]*(1+.75*np.sin(t*L*5.2+k*2.1))*r.uniform(.6,1.4); o=V(*[np.interp(t,T_,A_[:,i]) for i in range(3)]); sg=1 if (j+int(r.random()<.25))%2 else -1; big=(1-.50*t**2)*r.uniform(.70,1.18); room=.058
      if ty==0: d=nz(V(sg*r.uniform(.55,1.),-r.uniform(.25,.9),r.uniform(.05,.6))); l=min(.078*big,(room-abs(o[0]-x0))/max(abs(d[0]),.3)); st_=o+d*l*.22; stick(m,[o,st_],[.0018,.0014],hexc('#7d8f45'),4); leaf(m,st_,d,V(sg*.2,.45,1),l*.86,l*.86,rnd(r,['#5b9a3c','#6fae48','#4c8a34','#86bd57'][int(r.integers(4))]),prof=lambda q:np.sin(np.pi*np.clip(q*.90+.09,0,1)**.62)**.8,fold=.30,curl=.35,vein=4,vk=.05)
      elif ty==1:
        for s2 in(-1,1): d=nz(V(s2*r.uniform(.6,1.),r.uniform(-.7,.2),r.uniform(.1,.6))); l=.030*big; leaf(m,o,d,V(0,.3,1),l,l*.95,rnd(r,['#7fb050','#93c062','#6a9c42'][int(r.integers(3))]),prof=lambda q:np.sin(np.pi*np.clip(q*.86+.08,0,1))**.6,fold=.2,curl=.1,vein=0,vk=0)
      else: d=nz(V(sg*r.uniform(.30,.85),-r.uniform(.55,1.0),r.uniform(.05,.5))); l=min(.082*big,(room-abs(o[0]-x0))/max(abs(d[0]),.3)); leaf(m,o,d,V(sg*.25,.25,1),l,l*.52,rnd(r,['#5b9a36','#6cab42','#4b8a30','#7fb94c'][int(r.integers(4))]),fold=.4,curl=.4)
      t+=gap/L
  render('vine',m,res=(1024,2048),scale=2.,center=(.5,1.))
# ---- 蕨：一片大羽叶 ----
if want('fern'):
  reset(); r=np.random.default_rng(91); m=M(); ax=lambda t:V(.5+.006*np.sin(t*4),.004+t*.95,.10*np.sin(t*np.pi*.8)); stick(m,[ax(t) for t in np.linspace(0,.985,24)],np.linspace(.0085,.0022,24),hexc('#8fae4e'),6); N=30
  for k in range(N):
    for sg in(-1,1):
      t=.05+.925*(k+.5)/N; L=.255*np.sin(np.pi*min(1,t*.80+.17))**.85*r.uniform(.95,1.05); el=1.18-.55*t; d=nz(V(sg*np.sin(el),np.cos(el),-.10)); o=ax(t); a=13; T=np.linspace(0,1,a); q=np.cross(V(0,0,1),d); c0=rnd(r,['#3f7a30','#4a8836','#38702c'][k%3],.05)
      # 小羽片：两边圆圆的小齿，每个齿自己鼓一点
      nb=9; na=34; tt=np.linspace(0,1,na); uu=np.linspace(-1,1,nb); TT,UU=np.meshgrid(tt,uu,indexing='ij'); w=.0175*(1-tt**2.2)**.8*(.72+.28*np.abs(np.sin(tt*np.pi*8.5)))+.0008; Pm=o+d*(L*TT)[...,None]+q*(w[:,None]*UU)[...,None]+V(0,0,1)*(-.18*L*TT**2+.010*np.abs(np.sin(TT*np.pi*8.5))*(1-UU**2)+.004*np.abs(UU))[...,None]; c=c0*(1+.30*TT[...,None]+.10*np.abs(np.sin(TT*np.pi*8.5))[...,None]); kk=(np.abs(UU)<.14)[...,None]; c=np.where(kk,hexc('#a5c765'),c); m.grid(Pm,np.clip(c,0,1))
  render('fern',m)
# ---- 大叶子：照原来的轮廓做立体（轮廓不变，模型不用改） ----
def relief(name,src,ribs,h=.05,seed=1,center_x=.5,cols=('#4d9338','#6fb24a'),res=(1024,1024),asp=1.,vs=7,vein='#b9d97a',droop=.10):
  """src = 旧贴图那一格的透明边；按侧脉鼓起一垄一垄，叶缘往下卷"""
  A=cv2.resize(src[...,3],(int(320*asp),320),interpolation=cv2.INTER_AREA).astype(np.float32)/255; H,W=A.shape; D=cv2.distanceTransform((A>.5).astype(np.uint8),cv2.DIST_L2,5)/320; r=np.random.default_rng(seed); yy,xx=np.mgrid[0:H,0:W]; X=(xx+.5)/320; Y=1-(yy+.5)/320; u=X-center_x*asp; g=(Y*ribs-np.abs(u)*ribs*.55)%1; R_=np.abs(np.sin(g*np.pi))
  Z=h*(.55*R_*ss(.0,.10,np.abs(u))*ss(0,.05,D)+.45*ss(0,.10,D))+droop*np.sin(np.pi*np.clip(Y,0,1))*.6-droop*np.abs(u)*.8; Z=cv2.GaussianBlur(Z.astype(np.float32),(0,0),1.1)
  c=hexc(cols[0])*(1-R_[...,None]*.7)+hexc(cols[1])*(R_[...,None]*.7); c=c*(1+.10*(cv2.GaussianBlur(r.random((H,W)).astype(np.float32),(0,0),9)-.5)[...,None]*8*.5); ve=ss(.90,.985,np.cos(g*2*np.pi)*.5+.5)*ss(0,.03,D); c=c*(1-ve[...,None]*.55)+hexc(vein)*ve[...,None]*.55; mid=np.exp(-(u/.0085)**2); c=c*(1-mid[...,None])+hexc(vein)*1.05*mid[...,None]; Z=Z+.012*np.exp(-(u/.010)**2); eg=ss(.018,.004,D)[...,None]; c=c*(1-eg*.30)+hexc('#c9d98a')*eg*.18
  m=M(); G=np.stack([X,Y,Z],-1); keep=A>.40; idx=-np.ones((H,W),int); idx[keep]=np.arange(keep.sum()); q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); q=q[(q>=0).all(1)]; m.add(G[keep],np.clip(c,0,1)[keep],q); render(name,m,material(trans=.25,rough=.5,spec=.35),res=res,scale=1.,center=(asp/2,.5))
OLD=cv2.imread(os.environ.get('OUT','/home/claude/w4n')+'/leaf4_old.png',-1)
if want('mons'): reset(); relief('mons',OLD[1024:1536,512:1024],6.6,.06,cols=('#3c7f30','#5fa844'))
if want('banana'): reset(); relief('banana',OLD[1024:1536,1024:1216],24,.022,center_x=.5,asp=.375,res=(384,1024),cols=('#5a9e3c','#86c258'),droop=.06)
# ---- 棕榈叶：一片片细长小叶 ----
if want('palm'):
  reset(); r=np.random.default_rng(101); m=M(); ax=lambda t:V(.1875+.004*np.sin(t*4),.004+t*.94,.07*np.sin(t*2.6)); stick(m,[ax(t) for t in np.linspace(0,.99,20)],np.linspace(.0075,.0022,20),hexc('#a9b860'),6); N=40
  for k in range(N):
    for sg in(-1,1): t=.03+.95*(k+.5)/N; L=.185*np.sin(np.pi*min(1,t*.82+.17))**.7; el=1.02-.62*t; d=nz(V(sg*np.sin(el),np.cos(el),.12-.2*(k%2))); leaf(m,ax(t),d,V(0,0,1),L*r.uniform(.94,1.04),.0165,rnd(r,['#4c8f38','#5b9e40','#6bae48'][k%3],.06),fold=.8,curl=.22,tip=hexc('#9cc862'),na=12,nb=5,vein=0,vk=0)
  render('palm',m,res=(384,1024),scale=1.,center=(.1875,.5))
# ---- 四朵大花、四朵小野花（每朵一格） ----
def big(name,cnt,col,tip,core,cc,notch=.05,wid=None,stamen=None,cup=.35,layers=1,size=.45):
  reset(); r=np.random.default_rng(len(name)*7+cnt); m=M(); o=V(.5,.5,0)
  for l in range(layers):
    for k in range(cnt):
      th=k*2*np.pi/cnt+l*np.pi/cnt+.3; d=V(np.cos(th),np.sin(th),0); q=V(-d[1],d[0],0); R=size*(1-.24*l); T,U=np.meshgrid(np.linspace(0,1,22),np.linspace(-1,1,17),indexing='ij'); w=R*(wid or 1.9/cnt)*np.sin(np.pi*np.clip(T*.84+.09,0,1))**.8; rf=.02*np.sin(T*13+k)*np.abs(U)**2
      P=o+d*(R*T*(1-notch*(1-U**2)*ss(.8,1,T)))[...,None]+q*(w*U)[...,None]+V(0,0,1)*(R*(cup*T-.42*cup*T**2.6+.16*U**2*T+rf)+.03*l)[...,None]; kk=ss(.05,.75,T)[...,None]; c=hexc(core)*(1-ss(0,.32,T)[...,None])+(hexc(col)*(1-kk)+hexc(tip)*kk)*ss(0,.32,T)[...,None]; c=c*(1-.16*ss(.6,1,np.cos(U*14)*.5+.5)*(1-T*.7))[...,None]; m.grid(P,np.clip(c*r.uniform(.96,1.04),0,1))
  if stamen: stick(m,[V(.5,.5,.02),V(.52,.54,.16),V(.55,.60,.24)],[.018,.015,.010],hexc(stamen),8); [ball(m,V(.5+.05*t+r.normal(0,.014),.5+.10*t+r.normal(0,.014),.24*t+.02),.012,hexc('#ffd24a'),7,5) for t in np.linspace(.5,1.05,26)]
  else:
    ball(m,V(.5,.5,.03),size*.20,hexc(cc),18,10,.7)
    for k in range(60): a=k*2.4; q=size*.19*np.sqrt(k/60); ball(m,V(.5+np.cos(a)*q,.5+np.sin(a)*q,.03+size*.14*np.sqrt(max(0,1-(q/(size*.2))**2))),size*.022,np.clip(hexc(cc)*(1.12 if k%2 else .9),0,1),6,4)
  render(name,m,material(trans=.25,rough=.55,spec=.2),res=(512,512))
for a in(('h0',5,'#d93a34','#f2695a','#8c1a22','#ffd860',.06,None,'#ffb84a'),('h1',6,'#f08a24','#ffb65c','#c24a14','#5a48a8',.0,.26),('h2',5,'#a958cf','#d79af0','#6a2a98','#ffe58a',.05),('h3',6,'#f2ead2','#fffdf4','#d9d690','#f2c84a',.0,.30)):
  if want(a[0]): big(*a[:6],notch=a[6],wid=a[7] if len(a)>7 else None,stamen=a[8] if len(a)>8 else None)
for a in(('w0',14,'#f1efe6','#ffffff','#e9e2b8','#f0a820',.03,.17),('w1',7,'#f2b51e','#ffd94a','#d9861a','#d97a1a',.10,.34),('w2',6,'#8d5fc4','#b993e6','#5f3a98','#f4e27a',.04,.33),('w3',5,'#5a92d6','#93c2f2','#3a66b0','#fff4c0',.10,.42)):
  if want(a[0]): big(*a[:6],notch=a[6],wid=a[7],cup=.22,layers=2 if a[0]=='w0' else 1)
