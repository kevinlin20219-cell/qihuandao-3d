#!/usr/bin/env python3
"""第一章自己的草木图集：在共用 leaf.png 的底子上，把这一章用不到的格子（莲花、睡莲叶、木板）换成新植物，绿叶整体偏暖一点。→ $OUT/leaf1.png（2048²，和共用那张同样大，换上去内存不涨）
新格子：(1,2) 四条花穗 羽扇豆/毛地黄/一枝黄花/芒草；(2,2) 四小格 玉簪叶/红果枝/绣球/三叶草；(1,3) 金枫叶团；(3,3) 下半 橙罂粟/波斯菊/藤花"""
import numpy as np, cv2, os
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/w_ch1')
src=open(HERE+'/v1/tiles.py').read(); g0=src.index('SH=4; F=1<<SH'); exec(src[g0:src.index('\n',g0)]); a0=src.index('A=2048; im='); exec(src[a0:src.index("cluster(0,0,230")]); b0=src.index('def bloom('); exec(src[b0:src.index('for _ in range(44):')])
base=cv2.imread(OUT+'/leaf.png',-1).astype(np.float32)/255; im[:]=base[...,2::-1]; al[:]=base[...,3]
def warm(x,y,w,h,m):  # 只动绿的像素，白花粉花不动
  s=np.s_[y*CL:(y+h)*CL,x*CL:(x+w)*CL]; c=im[s]; g=np.clip((c[...,1]-np.maximum(c[...,0],c[...,2])*.96)*9,0,1)[...,None]; im[s]=np.clip(c*(1-g)+c*np.array(m,np.float32)*g,0,1)
for q in((0,0,1,1),(1,0,1,1),(1,1,1,1),(3,1,1,1)): warm(*q,(1.20,1.04,.72))
warm(2,0,1,1,(1.0,1.03,.78)); warm(0,1,1,2,(1.16,1.03,.76)); warm(2,1,1,1,(1.14,1.02,.74)); warm(3,0,1,1,(1.22,1.05,.80))
def calm(x,y,w,h,k,lift=0.):  # 树冠叶团：叶片之间的明暗差收小，先读到一团一团的体积，再看到叶子
  s=np.s_[y*CL:(y+h)*CL,x*CL:(x+w)*CL]; m=al[s]>.5; c=im[s]; L=(c*[.3,.59,.11]).sum(-1,keepdims=True).astype(np.float32); mu=float(L[m].mean()); t=(mu+(L-mu)*k+lift)/np.maximum(L,.02); im[s]=np.clip(c*t,0,1)
for q in((0,0,1,1),(1,0,1,1),(2,0,1,1)): calm(*q,.55,.02)
calm(1,1,1,1,.70); calm(0,1,1,2,.75); calm(3,0,1,1,.8)
def clear(x,y,w,h): im[y:y+h,x:x+w]=0; al[y:y+h,x:x+w]=0
clear(CL,2*CL,2*CL,CL); clear(CL,3*CL,CL,CL); clear(3*CL,3*CL+256,CL,192)
disc=lambda x,y,rx,ry,c,ox,oy,n=16:poly(np.stack([x+rx*np.cos(np.linspace(0,6.283,n)),y+ry*np.sin(np.linspace(0,6.283,n))],1),np.clip(c,0,1),ox,oy)
stem=lambda x,y0,y1,w,c,ox,oy:poly([(x-w,y0),(x+w,y0),(x+w*.5,y1),(x-w*.5,y1)],hexc(c),ox,oy)
# ---- 花穗：每条 128×512，根在下 ----
ox,oy=CL,2*CL; r=np.random.default_rng(31)
stem(64,508,14,3.4,'#6d8a3c',ox,oy)   # 羽扇豆：一轮一轮的豆形小花，轮与轮之间露出花梗，越往上越小越淡
def pea(x,y,a,l,w,c):  # 一朵豆形花：下面一片深的旗瓣，上面一片亮的翼瓣
  leaf(x,y,a,l,w,np.clip(c*.80,0,1),ox,oy,bend=.5 if np.cos(a)>0 else -.5,rib=False,tip=1.1); leaf(x,y-w*.10,a-(.32 if np.cos(a)>0 else -.32),l*.80,w*.66,np.clip(c*1.18+.03,0,1),ox,oy,bend=0,rib=False,tip=1.2)
for k in range(15):
  t=k/14; y=398-368*t**.92; hw=1-t*.66; c0_=hexc('#5b45b8')*(1-t)+hexc('#c3a2f0')*t
  for a in([np.pi-.34,-.34+.0,np.pi-.02,.02,np.pi+.62,-.62] if t<.86 else [np.pi+.7,-.7,-1.57]): c=c0_*r.uniform(.84,1.18); pea(64+np.cos(a)*4,y+r.normal(0,2.5),a+r.normal(0,.10),r.uniform(42,54)*hw,r.uniform(17,21)*(1-.35*t),c)
  if t<.8:
    for x_ in(-11,10): pea(64+x_*hw,y+7,-1.2 if x_>0 else -1.94,26*hw+4,15*(1-.3*t),c0_*r.uniform(1.0,1.25))
for a in(-2.5,-.65,-2.0,-1.1): leaf(64,486,a,52,20,hexc('#7da445'),ox,oy,bend=.3)
ox=CL+128; stem(64,508,16,4,'#76913f',ox,oy)   # 毛地黄：垂下来的钟形花，一侧密
for k in range(17):
  t=k/16; y=392-t*352; s=31*(1-t)**.55+6
  for sg in((-1,1,0) if t<.9 else (0,)):
    x=64+sg*s*.92; c=hexc('#d9579a')*(1-t)+hexc('#f3b7cf')*t; c=c*r.uniform(.9,1.1)*(1 if sg==0 else .88); a=np.pi/2-sg*.5; d=np.array([np.cos(a),np.sin(a)]); q=np.array([-d[1],d[0]]); p=np.array([x-sg*s*.45,y]); L=s*1.15; w=s*.42
    poly([p-q*w*.45,p+q*w*.45,p+d*L*.75+q*w*.85,p+d*L+q*w*1.05,p+d*L-q*w*1.05,p+d*L*.75-q*w*.85],c,ox,oy); e=p+d*L*.96; disc(e[0],e[1],w*.80,w*.40,c*.66,ox,oy,10)
for a in(-2.7,-.45,-2.2,-.9): leaf(64,492,a,58,24,hexc('#86a94a'),ox,oy,bend=.3)
ox=CL+256; stem(60,508,60,3.5,'#8a8f3c',ox,oy)   # 一枝黄花：斜枝上一串串金黄小花
for k in range(9):   # 细枝往两边拱出去、梢头下垂，每根枝上一溜小花，枝间大片透空
  t=k/8; y=344-t*300; L=54*(1-t)**.5+6
  for sg in(-1,1):
    y1=y+r.uniform(-10,10); q_=[(61+sg*L*f,y1-44*np.sin(f*1.9)*(1-.3*t)+20*f*f) for f in np.linspace(0,1,16)]
    poly(np.concatenate([np.array(q_)+[0,1.1],np.array(q_)[::-1]-[0,1.1]]),hexc('#98933a'),ox,oy)
    for n_,(x,yy) in enumerate(q_[2:]): s_=r.uniform(2.6,4.6)*(1.1-.35*n_/14); c=hexc(['#e3a11a','#f7c53c','#eeb226','#c98a14'][r.integers(4)])*r.uniform(.88,1.1); disc(x+r.normal(0,1.2),yy-r.uniform(1,5),s_,s_*1.1,c,ox,oy,7)
for k in range(9): t=k/8; y=486-t*170; sg=1 if k%2 else -1; leaf(60,y,-np.pi/2+sg*1.05,50*(1-.35*t),11,hexc('#87a03f'),ox,oy,bend=-sg*.4)
ox=CL+384; stem(62,510,120,2.6,'#b79a5a',ox,oy)   # 芒草的穗：细毛往上再往两边散，逆光时发亮
for k in range(300):   # 细毛，一侧稍重、整体往一边垂，像被风带着
  t=r.random()**.9; y=356-t*318; bx=62+10*np.sin(t*2.6)*t; sg=1 if r.random()<.62 else -1; a=-np.pi/2+sg*r.uniform(.05,.42)+.16; L=r.uniform(26,58)*(1-.35*t)*(.55+.9*np.sin(np.pi*min(1,t*.85+.12))); c=hexc(['#e9d6a6','#d9bd86','#f6e9c6','#c9a468'][r.integers(4)])*r.uniform(.84,1.04); e=(np.clip(bx+np.cos(a)*L,5,123),max(y+np.sin(a)*L,6)); q=np.array([-np.sin(a),np.cos(a)])*1.35; poly([(bx-q[0],y-q[1]),(bx+q[0],y+q[1]),e],c,ox,oy)
# ---- 2×2 小格（每格 256）----
ox,oy=2*CL,2*CL; t=np.linspace(0,1,24); w_=96*np.sin(np.pi*t**.72)**.85; y_=246-t*236; e_=1-t*.0   # 玉簪叶：宽叶、浅黄边、弧形叶脉
poly(np.concatenate([np.stack([128-w_,y_],1),np.stack([128+w_,y_],1)[::-1]]),hexc('#d7d37c'),ox,oy)
for sg,k in((-1,.90),(1,1.08)): poly(np.concatenate([np.stack([128+sg*w_*.86,y_*.96+6],1),np.stack([np.full(24,128.),y_*.96+6],1)[::-1]]),hexc('#6f9a3e')*k,ox,oy)
for sg in(-1,1):
  for f in(.26,.50,.72): x=128+sg*w_*f; poly(np.concatenate([np.stack([x-1.7,y_*.95+6],1),np.stack([x+1.7,y_*.95+6],1)[::-1]]),hexc('#527a2c')*(1.0 if sg<0 else 1.1),ox,oy,.75)
poly([(125,246),(131,246),(129,20),(127,20)],hexc('#c6cf7a'),ox,oy)
def sub(ox,oy,n,rad,ll,lw,cols,seed):  # 256 小格里的一团叶子
  r=np.random.default_rng(seed)
  for L in range(3):
    k=[.58,.84,1.12][L]
    for _ in range(int(n*[.4,.34,.26][L])):
      th=r.random()*6.283; rr=rad*np.sqrt(r.random())*[1,.92,.78][L]; x,y=128+rr*np.cos(th),128+rr*np.sin(th); a=th+r.normal(0,.7); l=r.uniform(*ll); c=hexc(cols[r.integers(len(cols))])*k*r.uniform(.9,1.1)*(1.14-.28*y/256); ex,ey=x+np.cos(a)*l,y+np.sin(a)*l
      if 5<ex<251 and 5<ey<251: leaf(x,y,a,l,r.uniform(*lw),c,ox,oy,bend=r.uniform(-.5,.5))
ox=2*CL+256; sub(ox,oy,105,88,(28,44),(17,25),['#5d8a36','#6f9c40','#4d762e'],41); r=np.random.default_rng(42)   # 红果枝：一簇簇小红果
for _ in range(9):
  cx,cy=128+r.uniform(-80,80),128+r.uniform(-80,80)
  for j in range(r.integers(4,8)): x,y=cx+r.normal(0,12),cy+r.normal(0,12); s=r.uniform(8,11); disc(x,y,s,s,hexc('#8e1f18'),ox,oy); disc(x-.8,y-1.2,s*.84,s*.84,hexc('#dc3a26')*r.uniform(.92,1.1),ox,oy); disc(x-s*.34,y-s*.38,s*.24,s*.24,hexc('#ffd2bd'),ox,oy,8)
ox,oy=2*CL,2*CL+256; r=np.random.default_rng(43); disc(128,128,114,114,hexc('#6a62b8'),ox,oy,40)   # 绣球：一个圆面上挤满四瓣小花，蓝紫粉渐变
for L in range(3):
  for _ in range(75):
    th=r.random()*6.283; q=(106-10*L)*np.sqrt(r.random()); x,y=128+q*np.cos(th),128+q*np.sin(th); f=np.clip((x-y)/300+.5+r.normal(0,.12),0,1); c=(hexc('#6f86e0')*(1-f)+hexc('#d58ad6')*f)*[.80,.95,1.12][L]; h='#%02x%02x%02x'%tuple(int(v) for v in np.clip(c*255,0,255)); bloom(x,y,r.uniform(17,22),4,h,'#f7efc9',ox,oy,w=.86,ph=r.random()*2,dark=.90)
ox,oy=2*CL+256,2*CL+256; r=np.random.default_rng(44)   # 三叶草：俯视，三片心形叶带浅色弯纹，几朵白花球
for _ in range(46):
  th=r.random()*6.283; q=98*np.sqrt(r.random()); x,y=128+q*np.cos(th),128+q*np.sin(th); s=r.uniform(15,22); a0_=r.random()*2; k=r.uniform(.72,1.15)
  for j in range(3):
    a=a0_+j*2.094; cx,cy=x+np.cos(a)*s*.62,y+np.sin(a)*s*.62; nx,ny=-np.sin(a),np.cos(a)
    if not(s<cx<256-s and s<cy<256-s): continue
    for sg in(-1,1): disc(cx+nx*sg*s*.26+np.cos(a)*s*.12,cy+ny*sg*s*.26+np.sin(a)*s*.12,s*.42,s*.42,hexc('#6c9a3a')*k*(1.08 if sg>0 else .92),ox,oy,12)
    disc(cx,cy,s*.20,s*.20,hexc('#b9cf83')*k,ox,oy,8)
for x,y in((84,92),(170,120),(120,186)):
  for j in range(26): a=r.random()*6.283; q=17*np.sqrt(r.random()); disc(x+q*np.cos(a),y+q*np.sin(a),4.4,4.4,hexc('#fff6ea')*(r.uniform(.84,1.0)) if j%4 else hexc('#eebfc6'),ox,oy,8)
# ---- 金枫叶团（1,3）：掌状叶，橙、金、一点红 ----
ox,oy=CL,3*CL; r=np.random.default_rng(51); GO=['#eaa22c','#f2bb3e','#dd7f22','#f5c955','#cf6420']
def maple(x,y,a,s,c):
  for j,(d,l) in enumerate(((-1.75,.55),(1.75,.55),(-.92,.86),(.92,.86),(0,1.05))): leaf(x-np.cos(a)*s*.05,y-np.sin(a)*s*.05,a+d,s*l,s*.40,c*(1.0+.05*(j%2)),ox,oy,bend=0,rib=j==4,tip=1.25)
for L in range(4):
  for _ in range([74,60,48,30][L]):
    th=r.random()*6.283; q=[186,178,160,130][L]*np.sqrt(r.random())*(1+.22*np.sin(3*th+1)); x,y=256+q*np.cos(th),256+q*np.sin(th)*.94; s=r.uniform(40,58); a=th+r.normal(0,.8)
    if not(s*.9<x<512-s*.9 and s*.9<y<512-s*.9): continue
    maple(x,y,a,s,hexc(GO[r.integers(5)])*[.52,.72,.92,1.10][L]*(1.14-.30*y/512))
# ---- (3,3) 下半：花头 ----
ox,oy=3*CL,3*CL+256; bloom(96,96,90,5,'#f4772a','#4a2a1c',ox,oy,w=1.02,dark=.86); disc(96,96,15,15,hexc('#f0c04a'),ox,oy)
bloom(288,96,90,8,'#f49ac1','#f2b53a',ox,oy,w=.52,dark=.90); ox+=384; r=np.random.default_rng(61)   # 藤花：一小串黄色喇叭花
for x,y,s in((40,52,30),(86,44,31),(64,96,34),(36,136,28),(90,142,30)): bloom(x,y,s,5,['#ffc93c','#ffb02e'][r.integers(2)],'#c8541c',ox,oy,w=.86,ph=r.random()*6,dark=.88)
# ---- 落叶单片（草地上散落用）：1632..2016 × 1984..2016，每片 32 像素，褐、赭、黄、暗橙 ----
ox,oy=1632,1984; r=np.random.default_rng(88); clear(1632,1984,384,32)
for k,h in enumerate(('#a8743a','#c98f35','#7d5430','#d9a63e','#b5602a','#8c6238','#c47a2c','#9a8a3e','#6f4a2c','#d08a34','#a85a2c','#b89440')): maple(16+32*k,17,-1.57+r.uniform(-.5,.5),r.uniform(12.2,13.4),hexc(h)*r.uniform(.92,1.04))
# ---- 树冠叶团：叶片缩小到六成，一团里叠更多小叶；近处不再像一片片折纸 ----
rs=np.random.default_rng(626)
for cx,cy,sc,n1_ in((0,0,.57,9),(1,0,.57,8),(1,3,.66,7)):
  s_=np.s_[cy*CL:(cy+1)*CL,cx*CL:(cx+1)*CL]; S0=im[s_].copy(); A0=al[s_].copy(); C1=np.zeros_like(S0); A1=np.zeros_like(A0); M0=cv2.GaussianBlur((A0>.5).astype(np.float32),(0,0),22)
  pts=[]; 
  while len(pts)<n1_:
    a=rs.random()*6.283; d=CL*.5*np.sqrt(rs.random())*(.40 if sc<.6 else .31); x,y=CL/2+np.cos(a)*d,CL/2+np.sin(a)*d
    if all((x-u)**2+(y-v)**2>(CL*.13)**2 for u,v in pts) or rs.random()<.02: pts.append((x,y))
  pts.sort(key=lambda q:-((q[0]-CL/2)**2+(q[1]-CL/2)**2))
  for x,y in pts:
    T=cv2.getRotationMatrix2D((CL/2,CL/2),float(rs.uniform(-55,55)),sc*float(rs.uniform(.92,1.08))); T[:,2]+=[x-CL/2,y-CL/2]; pm=S0*A0[...,None]; I1=cv2.warpAffine(pm,T,(CL,CL),flags=cv2.INTER_AREA); a1=cv2.warpAffine(A0,T,(CL,CL),flags=cv2.INTER_AREA)[...,None]; sh=cv2.GaussianBlur(a1[...,0],(0,0),7)[...,None]*.30; g=float(rs.uniform(.90,1.12))
    C1=C1*(1-sh*(1-a1)*A1[...,None]); C1=I1*g+C1*(1-a1); A1=(a1+A1[...,None]*(1-a1))[...,0]
  im[s_]=np.clip(C1/np.maximum(A1,1e-3)[...,None],0,1); al[s_]=np.where(A1>.5,np.maximum(A1,.95),A1)
# 透明处填邻近颜色（只重算改过的几格，其余沿用原图）
# 金枫的叶团：借橡树那一格的叶子形状，只换成柔和的橙褐色；明暗只来自叶片，不再是中间一块亮、边上一圈红
_s=np.s_[0:512,0:512]; _d=np.s_[1536:2048,512:1024]; _I=im[_s][:,::-1]; _A=al[_s][:,::-1]; _L=(_I@np.array([.30,.59,.11],np.float32)); _m=_A>.5; _lo,_hi=np.percentile(_L[_m],[4,96]); _t=np.clip((_L-_lo)/(_hi-_lo),0,1)[...,None]; _C=lambda *c:np.array(c,np.float32)
im[_d]=np.where(_t<.5,_C(.44,.28,.12)+(_C(.70,.49,.21)-_C(.44,.28,.12))*_t*2,_C(.70,.49,.21)+(_C(.85,.67,.35)-_C(.70,.49,.21))*(_t*2-1)); al[_d]=_A
# 柳条：叶子之间的小缝用深一点的绿垫实，远看不再是一排黑色小方孔
_a=al[512:1536,0:512]; _c=cv2.morphologyEx((_a>.5).astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,33)))*(_a<=.5); _w=cv2.GaussianBlur((_a>.5).astype(np.float32),(0,0),9)[...,None]+1e-4; _b=cv2.GaussianBlur(im[512:1536,0:512]*(_a>.5)[...,None].astype(np.float32),(0,0),9)/_w; _c=_c[...,None]>0; im[512:1536,0:512]=np.where(_c,_b*.70,im[512:1536,0:512]); al[512:1536,0:512]=np.where(_c[...,0],1.,_a)
# 叶团换成 Blender 渲的立体叶片（blender/leaves.py）：叶子大、有空隙、上亮下暗。整格的平均颜色对齐原来那格，着色器里的调色不用改
for nm_,cx,cy in(('oak0',0,0),('oak1',1,0),('birch0',2,0),('bush0',1,1),('maple0',1,3)):
  q_=cv2.imread(OUT+'/bl/'+nm_+'.png',-1); 
  if q_ is None: print('缺',nm_); continue
  s_=np.s_[cy*CL:(cy+1)*CL,cx*CL:(cx+1)*CL]; q_=cv2.resize(q_,(CL,CL),interpolation=cv2.INTER_AREA).astype(np.float32)/255; A_=q_[...,3]; I_=q_[...,2::-1]; m_=al[s_]>.5; m2=A_>.6; g_=np.clip(im[s_][m_].mean(0)/I_[m2].mean(0),.72,1.35); I_=np.clip(I_*g_,0,1); I_=np.clip(I_.mean((0,1))*0+(I_-I_[m2].mean(0))*1.06+I_[m2].mean(0),0,1); im[s_]=I_; al[s_]=np.where(A_>.5,np.maximum(A_,.95),A_); print(nm_,'调色',g_.round(2))
so_=(al>.93).astype(np.float32); f=im.copy(); a=so_.copy()[...,None]
for s in(1,2,4,8,16,40): w=cv2.GaussianBlur(so_,(0,0),s)[...,None]+1e-5; b=cv2.GaussianBlur(im*so_[...,None],(0,0),s)/w; f=np.where(a>.5,f,b); a=np.maximum(a,(w>.02)*1.)
o=np.concatenate([np.clip(f,0,1)[...,::-1],al[...,None]],-1); cv2.imwrite(OUT+'/leaf1.png',(o*255+.5).astype(np.uint8))
p=np.clip(f*al[...,None]+(1-al[...,None])*np.array([.45,.5,.55]),0,1); cv2.imwrite(OUT+'/leaf1_prev.jpg',cv2.resize((p[...,::-1]*255).astype(np.uint8),(1100,1100),interpolation=cv2.INTER_AREA)); print('leaf1.png')
