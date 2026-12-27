#!/usr/bin/env python3
"""第五章给环境引擎用的草木：在第二章 leaf2 图集上换两格（莲花格 → 竹叶、花灌木格 → 杜鹃），加竹丛、杜鹃丛；挑出要用的模型写 own_models.bin 和 leaf5.png。先跑 tiles.py、rocks_hi.py、veg.py、ch2/veg2.py。"""
import numpy as np, cv2, json, os, struct, sys
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/e5'); exec(open(D+'/../veg.py').read().split("RS=[(1,")[0])
A,CLP,SH,F=2048,512,4,16; _i=cv2.imread(OUT+'/leaf2.png',-1).astype(np.float32)/255; im=_i[...,2::-1].copy(); al=_i[...,3].copy(); hexc=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255
def poly(P,col,a=1.):
  P=np.asarray(P,float); x0,y0=np.maximum(np.floor(P.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(P.max(0)).astype(int)+2,A)
  if x1<=x0 or y1<=y0: return
  m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[np.round((P-[x0,y0])*F).astype(np.int32)],255,cv2.LINE_AA,SH); m=m.astype(np.float32)/255*a; k=m[...,None]; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-k)+k*np.asarray(col,np.float32); al[y0:y1,x0:x1]=np.maximum(al[y0:y1,x0:x1],m)
def clear(x,y): al[y:y+CLP,x:x+CLP]=0
def blade_(x,y,a,L,w,c,ox,oy):
  t=np.linspace(0,1,9); b=.35*np.sin(a); cx=x+np.cos(a)*L*t+0*t; cy=y+np.sin(a)*L*t+b*0*t+L*.10*t*t; hw=w*np.sin(np.pi*np.clip(t*.9+.08,0,1))**.8*(1-t*.35); hw[-1]=.4; nx,ny=-np.sin(a),np.cos(a); P1=np.stack([cx+nx*hw,cy+ny*hw],1); P2=np.stack([cx-nx*hw,cy-ny*hw],1); M=np.stack([cx,cy],1); Q=np.vstack([P1,P2])
  if Q[:,0].min()<ox+5 or Q[:,0].max()>ox+CLP-5 or Q[:,1].min()<oy+5 or Q[:,1].max()>oy+CLP-5: return
  poly(np.vstack([P1,M[::-1]]),c*1.08); poly(np.vstack([P2,M[::-1]]),c*.90)
# —— 竹叶：几根细枝，枝头一把把细长的叶子往下垂
r=np.random.default_rng(5); ox,oy=CLP,2*CLP; clear(ox,oy); tw=[]
for k in range(17): a=r.uniform(0,6.283); q=np.sqrt(r.random())*190; tw.append((ox+256+np.cos(a)*q,oy+216+np.sin(a)*q*.88,a))
for x,y,a in tw: poly([(ox+256-1.6,oy+226),(ox+256+1.6,oy+226),(x+1.2,y),(x-1.2,y)],hexc('#6f7f3a'))
for pas in range(3):
  for x,y,a in tw:
    for k in range((6,6,4)[pas]):
      b=np.pi/2+(np.cos(a)*-.75)+r.normal(0,.62); c=[hexc('#3f6b2c'),hexc('#557f35'),hexc('#7a9f4a')][pas]*r.uniform(.88,1.12); blade_(x+r.normal(0,9),y+r.normal(0,7),b,r.uniform(70,118),r.uniform(6.5,9.5),c,ox,oy)
# —— 杜鹃：小叶子垫底，上面一团团五瓣花
r=np.random.default_rng(9); ox,oy=3*CLP,CLP; clear(ox,oy)
def ell(x,y,rx,ry,a,col,n=12): t=np.arange(n)*6.2832/n; c,s=np.cos(a),np.sin(a); u,v=rx*np.cos(t),ry*np.sin(t); poly(np.stack([x+u*c-v*s,y+u*s+v*c],1),col)
for pas in range(3):
  for k in range(190):
    a=r.random()*6.283; q=np.sqrt(r.random())*222*(1+.06*np.sin(a*5)); x,y=ox+256+np.cos(a)*q,oy+256+np.sin(a)*q*.94; c=[hexc('#2f5a2c'),hexc('#44792f'),hexc('#6a9c3e')][pas]*r.uniform(.86,1.14); L=r.uniform(20,30); b=r.random()*6.283
    if abs(x-ox-256)+L<248 and abs(y-oy-256)+L<248: t=np.linspace(0,1,7); hw=7.5*np.sin(np.pi*np.clip(t*.92+.05,0,1)); nx,ny=-np.sin(b),np.cos(b); cx,cy=x+np.cos(b)*L*(t-.5),y+np.sin(b)*L*(t-.5); poly(np.vstack([np.stack([cx+nx*hw,cy+ny*hw],1),np.stack([cx-nx*hw,cy-ny*hw],1)[::-1]]),c)
cl=[(ox+256+np.cos(k*2.4)*np.sqrt((k+.4)/13)*188,oy+256+np.sin(k*2.4)*np.sqrt((k+.4)/13)*178,r.uniform(34,50)) for k in range(13)]
for x,y,q in cl:
  for k in range(15):
    a=r.random()*6.283; d=q*np.sqrt(r.random()); px,py=x+np.cos(a)*d,y+np.sin(a)*d*.9; s=r.uniform(12,17); c=hexc(['#f4eef2','#ffffff','#f6dfe9'][k%3])*r.uniform(.95,1.02); rt=r.random()*6
    if not(ox+22<px<ox+490 and oy+22<py<oy+490): continue
    ell(px+1.5,py+3,s*1.02,s*.9,0,hexc('#33552d'))
    for j in range(5): b=rt+j*1.2566; ell(px+np.cos(b)*s*.52,py+np.sin(b)*s*.52,s*.52,s*.36,b,np.minimum(c*(1.0 if j%2 else .95),1))
    ell(px,py,s*.17,s*.17,0,hexc('#d9718f'))
for k_,c_ in enumerate(('#86a552','#9db35e','#b3b56e','#4f7f3e','#6b9a4a','#c3cf95')): y_=2048-32-32; x_=1536+(8+k_)*32; im[y_:y_+32,x_:x_+32]=hexc(c_); al[y_:y_+32,x_:x_+32]=1     # 竹竿的三种颜色
e=cv2.GaussianBlur(al,(0,0),9); 
for ox,oy in((CLP,2*CLP),(3*CLP,CLP)):                       # 透明处填上周围的颜色，缩小时边上不发黑
  s=np.s_[oy:oy+CLP,ox:ox+CLP]; w=cv2.GaussianBlur(al[s],(0,0),7)[...,None]+1e-4; bl=cv2.GaussianBlur(im[s]*al[s][...,None],(0,0),7)/w; m=al[s].mean(); im[s]=np.where(al[s][...,None]>.02,im[s],np.where(w>.002,bl,im[s][al[s]>.5].mean(0)))
for n5,x5,y5 in(('bushA',CLP,CLP),('azal',3*CLP,CLP),('bushB',0,CLP),('azalP',0,2*CLP),('bam',CLP,2*CLP)):            # 灌木叶团、杜鹃花团：bl_plants.py 用 Blender 做的真叶子真花
  q5=cv2.imread(f'{OUT}/bl/{n5}.png' if n5[:4]=='azal' else f'{OUT}/bl6/'+dict(bushA='gb0',bushB='gb1',bam='wb0')[n5]+'.png',-1)      # 灌木：bl_leaf6.py 拍的一大把，小枝往外伸，不是圆球
  if q5 is None: continue
  q5=q5.astype(np.float32)/255; k5=q5[...,3:]; q5=cv2.resize(np.dstack([q5[...,:3]*k5,k5]),(CLP,CLP),interpolation=cv2.INTER_AREA); A5=q5[...,3]; C5=(q5[...,:3]/np.maximum(A5,1e-3)[...,None])[...,::-1]; w5=cv2.GaussianBlur(A5,(0,0),8)[...,None]; b5=cv2.GaussianBlur(C5*A5[...,None],(0,0),8)/np.maximum(w5,1e-4); m5=C5[A5>.9].mean(0); im[y5:y5+CLP,x5:x5+CLP]=np.where(A5[...,None]>.6,C5,np.where(w5>.004,b5,m5)); al[y5:y5+CLP,x5:x5+CLP]=np.clip(A5*1.1-.02,0,1)
_c=np.s_[2*CLP:3*CLP,2*CLP:3*CLP]; _y,_x=np.mgrid[0:CLP,0:CLP]; _r=np.hypot(_x-CLP/2,_y-CLP/2)/(CLP*.47); im[_c]=im[_c]*np.array([.60,.70,.62],np.float32)*(1.12-.34*np.clip(_r,0,1)[...,None]**2).astype(np.float32); im[_c]=im[_c]*(1-np.clip((_r-.88)/.12,0,1)[...,None]*.55)+hexc('#7a4a34')*np.clip((_r-.88)/.12,0,1)[...,None]*.55   # 睡莲叶：压暗，中间亮，边上一圈红褐
cv2.imwrite(OUT+'/leaf5.png',np.clip(np.dstack([im[...,::-1],al])*255+.5,0,255).astype(np.uint8))
BLF=[CELL(1,2)]; AZ=[CELL(3,1)]; GREEN=sw(16+2) if False else None
def bamboo(seed,n,H,far=False):
  r=np.random.default_rng(seed); b=B(); cen=np.array([0,H*.62,0]); u0=BARK[0]
  for k in range(n):
    a=k*2.4+r.random(); q=.28+.62*np.sqrt(k/n); o=np.array([np.cos(a)*q,-.25,np.sin(a)*q]); h=H*r.uniform(.80,1.06); d=np.array([np.cos(a),0,np.sin(a)]); lean=r.uniform(.20,1.55)*(1 if r.random()<.75 else 1.5); m=4 if far else 9; t=np.linspace(0,1,m); P=o+np.stack([d[0]*lean*t**2.4,h*t-.16*lean*t**3,d[2]*lean*t**2.4],1); rd=np.linspace(.062,.012,m)*r.uniform(.50,1.18); g=sw(24+k%3)
    tube(b,P,rd,4 if far else 6,(*g,*g),ao=np.linspace(.62,1.,m),wind=.55*t**2)
    if not far:                                            # 竹节：每隔一截鼓一圈，圈上发白、圈下压一道暗影
      yk=r.uniform(.25,.55); gn=sw(26)
      while yk<h*.62:
        i=yk/h*(m-1); i0=min(int(i),m-2); ax=nz(P[i0+1]-P[i0]); p=P[i0]+(P[i0+1]-P[i0])*(i-i0); rr=rd[i0]+(rd[i0+1]-rd[i0])*(i-i0); w5=.55*(yk/h)**2; tube(b,np.array([p-ax*.055,p-ax*.012]),[rr*1.03,rr*1.13],6,(*g,*g),ao=[.46,.40],wind=[w5,w5]); tube(b,np.array([p-ax*.012,p+ax*.012,p+ax*.040]),[rr*1.12,rr*1.19,rr*1.02],6,(*gn,*gn),ao=[.62,.80,.70],wind=[w5]*3); yk+=r.uniform(.52,.70)*(.85+.5*yk/h)
    for j in range(4 if far else 12):
      t_=.50+.50*(j+r.random())/(4 if far else 12); i=t_*(m-1); i0=min(int(i),m-2); p=P[i0]+(P[i0+1]-P[i0])*(i-i0); a2=r.random()*6.283; s=(1.75 if far else 1.02)*r.uniform(.78,1.2)*(1.12-.35*t_); e=p+np.array([np.cos(a2)*.30,-.40+r.uniform(-.06,.08),np.sin(a2)*.30])*s; nr=lambda Q,cen=cen:nz((Q-cen)*[1,.45,1]+[0,1.1,0]); rn=r.random(); ao=np.clip(.20+.80*t_**1.25,.18,1)
      card(b,e,nz(np.array([np.cos(a2+1.2),r.uniform(-.2,.7),np.sin(a2+1.2)])),nz(np.array([r.normal(0,.26),1,r.normal(0,.26)])),s,s,BLF[0] if r.random()<.5 else (BLF[0][2],BLF[0][1],BLF[0][0],BLF[0][3]),nr,[ao,.35+.45*t_,rn,1],.18*s)
  return b.out()
def lily5(seed,fl):
  """睡莲：几片圆叶子，中间一朵白里透粉的花（以前的花引用错了格子，画成一团荧光绿的竹叶）"""
  r=np.random.default_rng(seed); b=B(); u0,v0,u1,v1=LILY
  for k,(x,z,s) in enumerate([(0,0,.36),(.52,.2,.27),(-.3,.45,.23),(.16,-.5,.2)]):
    a=r.random()*6.28; u=np.array([np.cos(a),0,np.sin(a)]); w=np.array([-u[2],0,u[0]]); c=np.array([x,.012+k*.003,z]); b.add([c-u*s-w*s,c+u*s-w*s,c+u*s+w*s,c-u*s+w*s],[0,1,0],[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],[1,0,r.random(),1],[[0,2,1],[0,3,2]])
  if fl:
    for n_,el,L,q,g in((9,.30,.155,0,sw(13)),(8,.75,.135,.35,sw(7)),(6,1.15,.10,.1,sw(7))):
      for k in range(n_):
        a=k*6.283/n_+q; d=np.array([np.cos(a),0,np.sin(a)]); s_=np.array([-d[2],0,d[0]]); tip=np.array([.02,.03,.03])+d*L*np.cos(el)+[0,L*np.sin(el),0]; mid=np.array([.02,.03,.03])+d*L*.55*np.cos(el)+[0,L*.50*np.sin(el),0]; o=np.array([.02,.03,.03]); b.add([o,mid-s_*L*.27,tip,mid+s_*L*.27],nz(d*.5+[0,1,0]),[g]*4,[1,.02,.5,.7],[[0,1,2],[0,2,3]])
    b.add(np.array([[.02,.075,.03]]*4)+np.array([[-.028,0,-.028],[.028,0,-.028],[.028,0,.028],[-.028,0,.028]]),[0,1,0],[sw(8)]*4,[1,.02,.5,.7],[[0,2,1],[0,3,2]])
  return b.out()
def bushp(seed,cells,wt,blobs=None,n=74,size=.50,flat=.86):
  """灌木：一小团一小团的叶子，每团都朝着镜头（着色器里展开，vcol.a = 247/255 做记号，vcol.g = 大小）；花团夹在叶团中间，露得出绿叶"""
  r=np.random.default_rng(seed); b=B(); blobs=blobs or [([0,.42,0],.60),([.44,.34,.14],.44),([-.40,.33,-.2],.46),([.05,.31,-.45],.42),([-.1,.33,.44],.42)]; cen=np.array([0,.15,0]); wt=np.array(wt,float)/sum(wt); H1=max(bc[1]+br*flat for bc,br in blobs)
  for bc,br in blobs:
    bc=np.array(bc,float); m=max(6,int(n*br*br)); g=np.arange(m)+.5; ph=np.arccos(1-2*g/m); th=np.pi*(1+5**.5)*g+r.random()*6
    for d in np.stack([np.cos(th)*np.sin(ph),np.cos(ph)*flat,np.sin(th)*np.sin(ph)],1):
      if d[1]<-.45 and r.random()<.75: continue
      p=bc+d*br*r.uniform(.62,1.02); p[1]=max(p[1],.155); q=r.random(); k=int(np.searchsorted(np.cumsum(wt),q)); k=0 if d[1]<-.05 else min(k,len(cells)-1); u=cells[k]; u=u if r.random()<.5 else(u[2],u[1],u[0],u[3]); hh=np.clip(p[1]/H1,0,1); inn=np.linalg.norm((p-bc)/br); ao=np.clip(.16+.58*hh**.9+.26*np.clip(inn,0,1)**2,.14,1); s_=min(size*r.uniform(.80,1.18)*(1. if k==0 else .86),(p[1]+.06)*2.1)
      b.add(np.tile(p,(4,1)),nz(.65*nz(d)+.35*nz((p-cen)*[1,1.25,1])+[0,.15,0]),[(u[0],u[3]),(u[2],u[3]),(u[2],u[1]),(u[0],u[1])],[ao,s_,r.random(),247/255],[[0,1,2],[0,2,3]])
  return b.out()
G_A,G_B,F_W,F_P=CELL(1,1),CELL(0,1),CELL(3,1),CELL(0,2); TALL=[([0,.50,0],.52),([.24,.80,.10],.42),([-.26,.62,-.12],.44),([.10,.38,-.40],.42),([-.12,.34,.40],.40)]; LOW=[([0,.26,0],.50),([.50,.22,.10],.40),([-.48,.24,-.10],.42),([.12,.20,-.44],.38),([-.10,.22,.46],.38)]
def blade5(b,o,d,L,w,lean,segs,rnd,r,uv=(0,0),ao0=.32,ao1=1.,wind=1.,a1=None):
  """细草叶：根埋在土里，中间最宽，往外弯，叶面慢慢拧过去（不会整片侧对镜头变成一条虚线）"""
  s=np.array([-d[2],0,d[0]]); th=r.uniform(-.5,.5); tw=r.choice([-1,1])*r.uniform(.7,1.5); P=[];U=[];Cc=[]
  for j in range(segs+1):
    t=j/segs; c=np.array(o)+d*L*lean*t**1.8+[0,L*(t-.42*lean*t**2.6),0]; ww=max(w*(.62+.38*np.sin(np.pi*min(1,t*1.15)))*(1-t**2.4),.0036); q=s*np.cos(th+tw*t)+d*np.sin(th+tw*t); col=[ao0+(ao1-ao0)*t**.8,wind*t*t,rnd,t if a1 is None else a1]; P+=[c-q*ww/2,c+q*ww/2]; U+=[uv,uv]; Cc+=[col,col]
  I=[]; [I.extend([[2*j,2*j+1,2*j+3],[2*j,2*j+3,2*j+2]]) for j in range(segs)]; b.add(P,nz(np.array([d[0]*.35,1,d[2]*.35])),U,Cc,I); return P[-1]
def gr5(seed,n,L,w,rad,segs=3):
  r=np.random.default_rng(seed); b=B()
  for k in range(n): a=r.random()*6.283; q=rad*np.sqrt(r.random()); d=np.array([np.cos(a),0,np.sin(a)]); blade5(b,[np.cos(a*1.7+k)*q,-.08,np.sin(a*1.7+k)*q],d,L*r.uniform(.45,1.12),w*r.uniform(.7,1.25),r.uniform(.25,.95),segs,r.random(),r)
  return b.out()
def fl5(seed,cx,h,s,n):
  r=np.random.default_rng(seed); b=B()
  for k in range(n):
    a=r.random()*6.283; q=.17*np.sqrt(r.random()); o=np.array([np.cos(a)*q,-.03,np.sin(a)*q]); H=h*r.uniform(.65,1.15); d=np.array([np.cos(a),0,np.sin(a)]); tip=np.array(blade5(b,o,d,H,.009,r.uniform(.12,.34),3,r.random(),r,sw(3),.5,.9,.7,1.))
    nrm=nz(np.array([d[0]*.35+r.normal(0,.18),1,d[2]*.35+r.normal(0,.18)])); ss_=s*r.uniform(.8,1.2); card(b,tip,nrm,nz(np.array([r.random()-.5,.02,r.random()-.5])),ss_,ss_,CELL((cx%2)*.5,3+(cx//2)*.5,.5,.5,.003),nz(nrm*.5+[0,.8,0]),[1,.7,r.random(),1],-ss_*.12)
    for j in range(2): e=a+1.5+j*2.4+r.random(); blade5(b,o,np.array([np.cos(e),0,np.sin(e)]),H*r.uniform(.5,.8),.017,r.uniform(.5,1.),3,r.random(),r,sw(3),.45,.95,.4,1.)
  return b.out()
def host5(seed,n=11,res=9):
  """玉簪：一丛圆圆的大叶子，中间绿、边上一圈浅色"""
  r=np.random.default_rng(seed); b=B(); g0,g1=sw(27),sw(28); ue=(g0[0]+g1[0])/2
  for k in range(n):
    a=k*2.4+r.uniform(-.2,.2); d=np.array([np.cos(a),0,np.sin(a)]); s=np.array([-d[2],0,d[0]]); inn=k/n; L=r.uniform(.34,.44)*(1.05-.35*inn); W=L*r.uniform(.56,.68); r0=.10+.16*(1-inn); up=.16+.26*inn; P=[];Nn=[];U=[];Cc=[]; rn=r.random()
    base=d*r0*.5+[0,up*.55,0]; nu=res; nv=res; tlt=.25+.75*inn
    for i in range(nv):
      t=i/(nv-1); c=base+d*(r0*.5+L*t)+[0,up*.45+L*(tlt*t*.55-.62*t*t),0]; hw=W*.5*np.sin(np.pi*np.clip(t*.93+.05,0,1)**.72)
      for j in range(nu):
        u=j/(nu-1)*2-1; P.append(c+s*hw*u+[0,.10*hw*abs(u)+.012*np.sin(t*9+k)*abs(u),0]); Nn.append(nz(d*(.1+.5*t)+s*u*-.22+[0,1,0])); U.append((ue+(abs(u)-.72)*.011,g0[1]+(t-.5)*.011)); Cc.append([np.clip(.42+.42*inn+.22*t,0,1)*(1-.20*(j%2)*(1-.6*abs(u))*(res>5)),.10+.3*t,rn,.95])
    I=[]; [I.extend([[i*nu+j,(i+1)*nu+j,i*nu+j+1],[i*nu+j+1,(i+1)*nu+j,(i+1)*nu+j+1]]) for i in range(nv-1) for j in range(nu-1)]; b.add(P,np.array(Nn),U,Cc,I)
    st=[P[2]-0*d,base*.5+[0,.03,0],np.array([0,-.05,0])]; tube(b,[st[2],st[1],st[0]],[.012,.010,.007],3,(*g0,*g0),ao=[.75,.85,.9],wind=[0,.05,.1])
  return b.out()
def mush5(seed):
  """蘑菇：圆圆的红帽子、白点是圆的、脚下一圈褶"""
  b=B(); r=np.random.default_rng(seed)
  def lat(prof,o,s,sw_,m,ao): 
    pr=np.array(prof,float); u,v=sw(sw_); a=np.arange(m)*6.283/m; tg=np.gradient(pr,axis=0); P=[];Nn=[];I=[]
    for i,(q,h) in enumerate(pr): P+=[[o[0]+q*s*np.cos(t),o[1]+h*s,o[2]+q*s*np.sin(t)] for t in a]; nx,ny=tg[i][1],-tg[i][0]; Nn+=[[np.cos(t)*nx,ny,np.sin(t)*nx] for t in a]
    for i in range(len(pr)-1): I+=[[i*m+j,(i+1)*m+j,i*m+(j+1)%m] for j in range(m)]+[[i*m+(j+1)%m,(i+1)*m+j,(i+1)*m+(j+1)%m] for j in range(m)]
    b.add(P,nz(np.array(Nn)),np.tile([u,v],(len(P),1)),[[ao[0]+(ao[1]-ao[0])*(i/(len(pr)-1)),0,.5,0] for i in range(len(pr)) for _ in a],I)
  for x,z,s in((0,0,1.),(.14,.07,.62),(-.09,.12,.48)):
    H=.13*s; lat([(.030,-.03),(.021,.05),(.018,.13)],(x,0,z),s,1,8,(.5,.75)); lat([(.022,.004),(.074,-.004),(.082,.004),(.080,.018),(.066,.042),(.042,.060),(.018,.068),(.001,.070)],(x,H,z),s,0,14,(.62,1.))
    for j in range(7): a=j*2.4+.4; q=[.0,.034,.036,.056,.058,.068,.070][j]*s; y_=np.interp(q/s,[0,.018,.042,.066,.080],[.070,.068,.060,.042,.018])*s+H; n=nz(np.array([np.cos(a)*q/s*14,1.,np.sin(a)*q/s*14])*[1,1,1]); t1=nz(np.cross(n,[.1,.2,1.])); t2=np.cross(n,t1); c=np.array([x+np.cos(a)*q,y_,z+np.sin(a)*q])+n*.0018*s; k=np.arange(7)*6.283/7; rr=r.uniform(.007,.012)*s; u,v=sw(1); b.add(np.vstack([c+n*.001*s,c+rr*(np.cos(k)[:,None]*t1+np.sin(k)[:,None]*t2)-n*.001*s]),n,np.tile([u,v],(8,1)),[1,0,.5,0],[[0,1+(i+1)%7,1+i] for i in range(7)])
  return b.out()
def pebb5(seed):
  """路边的小石子：圆的，一半埋在土里"""
  r=np.random.default_rng(seed); P=[];N_=[];C_=[];F=[];k0=0; V_=(ico(1),ico(0))
  for k in range(int(r.integers(3,8))):
    v1,f1=V_[0 if k<2 else 1]
    s=r.uniform(.045,.10)*(1.35 if k==0 else 1); a=r.random()*6.28; d=0 if k==0 else r.uniform(.16,.55); w_=r.normal(0,1.6,(3,2)); q=v1*(1+.09*np.sin(v1@w_[:,0]+k)+.06*np.sin(v1@w_[:,1]*2))[:,None]*[s,s*.58,s*r.uniform(.68,.95)]; P.append(q+[np.cos(a)*d,-s*.10,np.sin(a)*d]); N_.append(nz(v1*[1,1.5,1])); C_.append(np.stack([np.clip(.26+.52*(v1[:,1]+.05),.10,.66),0*v1[:,0],0*v1[:,0]+.45,0*v1[:,0]],1)); F.append(f1+k0); k0+=len(v1)
  P=np.concatenate(P); return dict(p=P,n=np.concatenate(N_),u=np.zeros((len(P),2)),c=np.concatenate(C_),i=np.concatenate(F))
NEW={'gr5':gr5(1,17,.34,.0195,.17),'gr5_b':gr5(2,17,.38,.0180,.19),'grT5':gr5(3,15,.78,.0190,.15,4),'mush':mush5(1),'flW':fl5(1,0,.30,.115,6),'flY':fl5(2,1,.26,.10,6),'flP':fl5(3,2,.36,.10,7),'flB':fl5(4,3,.24,.085,7),'host5':host5(1),'host5_b':host5(5,9),'host5f':host5(1,9,4),'pebb':pebb5(1),'pebb_b':pebb5(7),'pebb_c':pebb5(13),'pebb_d':pebb5(22),'bamboo':bamboo(3,9,7.6),'bamboo_b':bamboo(8,7,6.6),'bambF':bamboo(5,6,7.4,True),'azal':bushp(4,[G_A,F_W],(.60,.40)),'azal_b':bushp(9,[G_A,F_P],(.55,.45),LOW),'lily':lily5(1,0),'lily_b':lily5(2,1),'grL':gr5(31,34,1.0,.058,.26,5),'bushC':bushp(5,[G_B,G_A],(.7,.3),[([0,.10,0],.42),([.52,.08,.12],.34),([-.47,.09,-.15],.36),([.12,.07,-.50],.32),([-.12,.08,.52],.34),([.42,.06,-.42],.26)],80,.32,.62),'bushA':bushp(1,[G_A],(1,),TALL,80),'bushB':bushp(2,[G_B],(1,),None,74,.46)}
rd=open(OUT+'/own_models.bin','rb').read(); hl=struct.unpack('<I',rd[:4])[0]; J=json.loads(rd[4:4+hl]); body=rd[4+hl:]; keep=['oak','oak_b','oak_c','oakF','oakF_b','pine','pine_b','pineF','pineF_b','fern','fence','fence_b','oak_d']; hd={}; bl=[]; off=0; ks=list(J); o_=sorted((v[0],k) for k,v in J.items()); nxt={k:(o_[i+1][0] if i+1<len(o_) else len(body)) for i,(_,k) in enumerate(o_)}
for k in keep:
  if k not in J: print('没有',k); continue
  q=body[J[k][0]:nxt[k]]
  if k[:4]=='pine':                                       # 松树尖：最上面几层往下靠拢，不像一节节脱开的箭头
    nv=J[k][1]; P5=np.frombuffer(q[:nv*12],'<f4').reshape(-1,3).copy(); H5=P5[:,1].max(); y5=P5[:,1]; b5=.60*H5; t5=np.clip((y5-b5)/(H5-b5),0,1); P5[:,1]=np.where(y5>b5,b5+(y5-b5)*(1-.34*t5),y5); P5[:,[0,2]]*=(1+.30*np.clip((t5-.35)/.5,0,1)*(1-.0*t5))[:,None]; q=P5.astype('<f4').tobytes()+q[nv*12:]
  hd[k]=[off,*J[k][1:]]; bl.append(q); off+=len(q)
for k,m in NEW.items():
  p=m['p'].astype('<f4').tobytes(); n=np.concatenate([np.clip(np.round(m['n']*127),-127,127),np.zeros((len(m['p']),1))],1).astype('i1').tobytes(); u=np.clip(np.round(m['u']*65535),0,65535).astype('<u2').tobytes(); c=np.clip(np.round(m['c']*255*([1,1,1,1] if k in('gr5','gr5_b','grT5','pebb','pebb_b','pebb_c','pebb_d') else [.9,1,1,1])),0,255).astype('u1').tobytes(); i=m['i'].astype('<u2').tobytes(); i+=b'\0'*(-len(i)%4); q=p+n+u+c+i; hd[k]=[off,len(m['p']),len(m['i'])*3]; bl.append(q); off+=len(q); print(k,len(m['i']),'tris')
j=json.dumps(hd).encode(); j+=b' '*(-len(j)%4); open(OUT+'/own5.bin','wb').write(struct.pack('<I',len(j))+j+b''.join(bl)); print('own5.bin',off//1024,'KB',list(hd))
