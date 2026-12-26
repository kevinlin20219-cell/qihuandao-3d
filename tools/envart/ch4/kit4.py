"""第四章造型小工具：在 veg.py 的 B / lathe / tube / log / beam 上再加几样。色块编号 32..63 见 tiles4.py 的 SW4"""
import os, sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from veg import *
CREAM,VERD,VERDD,BRICK,TERRA,TERRAL,BRASS,BRASSD,COPPER,TEAL,TEALL,TEALD,RED,PDEEP,PINK,PLIGHT,YEL,ORG,STONEL,STONEM,SOIL,MOSS,STEEL,STEELD,CLOTH,CLOTHL,WATER_,LEAFL,LEAFM,DARK,WARM,WHITE=range(32,64)
MON=CELL(1,2); BAN=CELL(2,2,.375,1); PAL=CELL(2.375,2,.375,1); BRK=CELL(3.5,2,.5,.5,.002); STN=CELL(3.5,2.5,.5,.5,.003); IRON=(3/4+.004,(3*512+268)/2048,1-.004,(3*512+364)/2048); HIB=[CELL(2.75,2+k*.25,.25,.25,.003) for k in range(4)]
V=lambda *a:np.array(a,float)
# 朝镜头的叶团：大小存在顶点色 A 里（绿叶 232..252、花 134..166，指数刻度 .16 米起），着色器 GL_PUFF 用同一条公式
pz=lambda pink,q:.16*np.exp(q*np.where(pink,.09,.155)); pq=lambda pink,s:np.clip(np.round(np.log(np.maximum(s,.16)/.16)/np.where(pink,.09,.155)),0,np.where(pink,32,20)); pa=lambda pink,q:(np.where(pink,134,232)+q)/255.
PFC=((-1,1),(1,1),(1,-1),(-1,-1))
def puffize(m):
  """把一片片平贴的叶丛卡片（整格的叶子、灌木、花）换成朝镜头的叶团：从侧面看不再是一条条碎纸片"""
  p,n,u,c,I=[np.asarray(m[k]) for k in 'pnuci']; N=len(p); keep=np.ones(N,bool); out=[]
  for cell,pink in [(q,False) for q in OA+BU+FB[:1]]+[(CH[0],True)]:
    k5=np.array([(cell[0],cell[3]),(cell[2],cell[3]),(cell[2],cell[1]),(cell[0],cell[1])]); hit=np.ones(max(0,N-3),bool)
    for j in range(4): hit&=np.abs(u[j:N-3+j]-k5[j]).max(1)<1e-6
    for i in np.where(hit)[0]:
      a=c[i,3]*255
      if not keep[i] or (a<253 if not pink else abs(a-178.5)>2): continue
      iv=not pink and cell is BU[0] and np.linalg.norm(p[i+1]-p[i])<.95; n5=5 if i+4<N and np.abs(u[i+4]-(k5[0]+k5[2])/2).max()<1e-6 else 4; s=np.linalg.norm(p[i+1]-p[i]); q=float(pq(pink,s*1.04)); z=float(pz(pink,q)); o=p[i:i+4].mean(0); nn=nz(n[i:i+n5].mean(0)); cc=c[i:i+n5].mean(0).copy(); cc[3]=float(pa(pink,q)); keep[i:i+n5]=False; out.append((o,nn,cc,z,np.array([(OA[1][0],OA[1][3]),(OA[1][2],OA[1][3]),(OA[1][2],OA[1][1]),(OA[1][0],OA[1][1])]) if iv else k5))   # 爬藤、垂挂的小叶丛统一换成心形藤叶
  if not out: return m
  mp=-np.ones(N,int); mp[keep]=np.arange(keep.sum()); I=I[keep[I].all(1)]; I=mp[I]; P=[p[keep]];M_=[n[keep]];U=[u[keep]];C=[c[keep]];F=[I]; b=int(keep.sum())
  for o,nn,cc,z,k5 in out: P.append(o+np.array([(x*z/2,0,y*z/2) for x,y in PFC])); M_.append(np.tile(nn,(4,1))); U.append(k5); C.append(np.tile(cc,(4,1))); F.append(np.array([[0,1,2],[0,2,3]])+b); b+=4
  return dict(p=np.concatenate(P),n=np.concatenate(M_),u=np.concatenate(U),c=np.concatenate(C),i=np.concatenate(F))
def quad(b,P,n=None,cell=None,s=CREAM,ao=1.,rnd=.5,a=0.,wind=0.):
  """四边形 P（逆时针）；cell = 贴图格（P[0] 左下、P[1] 右下、P[2] 右上、P[3] 左上），不写就是纯色 s"""
  P=np.asarray(P,float); n=nz(np.cross(P[1]-P[0],P[3]-P[0])) if n is None else n; c=np.zeros((4,4)); c[:,0]=ao; c[:,1]=wind; c[:,2]=rnd; c[:,3]=a
  U=np.tile(sw(s),(4,1)) if cell is None else [(cell[0],cell[3]),(cell[2],cell[3]),(cell[2],cell[1]),(cell[0],cell[1])]; b.add(P,n,U,c,[[0,1,2],[0,2,3]])
def bar(b,p0,p1,w,h=None,s=CREAM,ao=1.,up=(0,1,0),caps=True,cell=None):
  """方杆 p0→p1；w = 横向宽，h = 沿 up 方向的高"""
  p0,p1=V(*p0),V(*p1); h=h or w; d=p1-p0; L=np.linalg.norm(d); d=d/L; up=V(*up); up=V(1,0,0) if abs(d@up)>.97 else up; r=nz(np.cross(d,up)); u=np.cross(r,d); r=r*w/2; u=u*h/2; A=[p0-r-u,p0+r-u,p0+r+u,p0-r+u]; Z=[q+p1-p0 for q in A]
  if cell is WOOD:                                                        # 木料：木纹顺着杆子走，一根用一块板子的花纹
    q=int(abs(p0[0]*7.3+p0[2]*5.1+p0[1]*3.7)*10)%4; w_=(WOOD[2]-WOOD[0])/4; h_=(WOOD[3]-WOOD[1])*min(.94,L/1.7+.05); cell=(WOOD[0]+w_*(q+.10),WOOD[1]+.004,WOOD[0]+w_*(q+.90),WOOD[1]+.004+h_)
    for i in range(4): j=(i+1)%4; quad(b,[A[j],A[i],Z[i],Z[j]],nz((A[i]+A[j])/2-p0),cell,s,ao*(1. if i!=0 else .75))
  else:
   for i in range(4): j=(i+1)%4; quad(b,[A[i],Z[i],Z[j],A[j]],nz((A[i]+A[j])/2-p0),cell,s,ao)
  if caps: quad(b,A,-d,None,s,ao); quad(b,Z,d,None,s,ao)
def boxc(b,c,s,cell,ao=1.,ry=0.,faces='xXzZY',m=1.):
  """贴图方块：每面按米数平铺（砖墙 m=1 米一张、石砖任意），长的面自动切成一段段"""
  c=V(*c); hx,hy,hz=np.array(s)/2; co,si=np.cos(ry),np.sin(ry); R=lambda q:V(q[0]*co+q[2]*si,q[1],-q[0]*si+q[2]*co)+c
  F={'Z':(V(-hx,-hy,hz),V(1,0,0),V(0,1,0),2*hx,2*hy),'z':(V(hx,-hy,-hz),V(-1,0,0),V(0,1,0),2*hx,2*hy),'X':(V(hx,-hy,hz),V(0,0,-1),V(0,1,0),2*hz,2*hy),'x':(V(-hx,-hy,-hz),V(0,0,1),V(0,1,0),2*hz,2*hy),'Y':(V(-hx,hy,hz),V(1,0,0),V(0,0,-1),2*hx,2*hz)}
  for f in faces:
    o,e1,e2,L,H=F[f]; n1=max(1,int(np.ceil(L/m-1e-6))); n2=max(1,int(np.ceil(H/m-1e-6)))
    for i in range(n1):
      for j in range(n2):
        a0,a1=i*m,min(L,(i+1)*m); b0,b1=j*m,min(H,(j+1)*m); u0_,u2_=(cell[0],cell[2]) if (i*7+j*3+len(b.p))%2==0 or m==1. else (cell[2],cell[0]); u1=u0_+(u2_-u0_)*(a1-a0)/m; v0_,v2_=(cell[3],cell[1]) if m==1. or (i*5+j+len(b.p)//2)%2==0 else (cell[1],cell[3]); v1=v0_-(v0_-v2_)*(b1-b0)/m
        P=[R(o+e1*a0+e2*b0),R(o+e1*a1+e2*b0),R(o+e1*a1+e2*b1),R(o+e1*a0+e2*b1)]; b.add(P,nz(np.cross(P[1]-P[0],P[3]-P[0])),[(u0_,v0_),(u1,v0_),(u1,v1),(u0_,v1)],[[ao*.8,0,.5,0],[ao*.8,0,.5,0],[ao,0,.5,0],[ao,0,.5,0]] if f!='Y' else [ao,0,.5,0],[[0,1,2],[0,2,3]])
def blob(b,c,s,sw_=CREAM,e=.35,m=28,n=14,cell=None,ao0=.62,ao1=1.,top=1.,bot=-1.):
  """圆角方块 / 圆球（超椭球）：e=1 是椭球，e 越小越方；top/bot 可以截掉上下"""
  c=V(*c); s=V(*s); P=[];N_=[];U=[];C=[];f=lambda x,q:np.sign(x)*np.abs(x)**q
  for i in range(n+1):
    ph=np.pi*(i/n-.5)*(top if i>n/2 else -bot)
    for j in range(m+1):
      th=2*np.pi*j/m; cx,cz=f(np.cos(th),e),f(np.sin(th),e); q=f(np.cos(ph),e); P.append(c+s*V(cx*q,f(np.sin(ph),e),cz*q)); N_.append(V(f(np.cos(th),2-e)*f(np.cos(ph),2-e),f(np.sin(ph),2-e),f(np.sin(th),2-e)*f(np.cos(ph),2-e))/s); t=abs((j/m*4)%2-1); v=i/n
      U.append(sw(sw_) if cell is None else (cell[0]+(cell[2]-cell[0])*t,cell[1]+(cell[3]-cell[1])*(1-abs(v*2-1)*.98))); C.append([ao0+(ao1-ao0)*np.clip(np.sin(ph)*.5+.5,0,1)**.7,0,.5,0])
  I=[]; [I.extend([[i*(m+1)+j,(i+1)*(m+1)+j,i*(m+1)+j+1],[i*(m+1)+j+1,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1]]) for i in range(n) for j in range(m)]; b.add(P,nz(np.array(N_)),U,C,I)
def pipe(b,P,r,s=COPPER,m=8,ao=1.): u,v=sw(s); P=np.array(P,float); tube(b,P,np.full(len(P),r),m,(u,v,u,v),ao=np.full(len(P),ao))
def smooth(P,n=6):
  P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
  for i in range(1,len(Q)-2):
    for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*Q[i])+(-Q[i-1]+Q[i+1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t**2+(-Q[i-1]+3*Q[i]-3*Q[i+1]+Q[i+2])*t**3))
  return np.array(o+[Q[-2]])
def disc(b,c,n,r,s,m=16,ao=1.,r0=0.):
  c=V(*c); n=nz(V(*n)); a=nz(np.cross(n,[.3,.9,.2])); q=np.cross(n,a); t=np.arange(m)*2*np.pi/m; R=(np.cos(t)[:,None]*a+np.sin(t)[:,None]*q); u=np.tile(sw(s),(m+1,1)); b.add(np.vstack([c[None],c+R*r]),n,u,[ao,0,.5,0],[[0,1+j,1+(j+1)%m] for j in range(m)])
def rod(b,p0,p1,r,s,m=10,ao=1.,r1=None,caps=True):
  p0,p1=V(*p0),V(*p1); u,v=sw(s); r1=r if r1 is None else r1; tube(b,[p0,p1],[r,r1],m,(u,v,u,v),ao=np.array([ao,ao])); d=nz(p1-p0)
  if caps: disc(b,p0,-d,r,s,m,ao); disc(b,p1,d,r1,s,m,ao)
def rivets(b,P,n,r=.035,s=BRASSD):
  for p in P: rod(b,p,V(*p)+V(*n)*r*.7,r,s,6,1.,r*.6)
def strip(b,o,d,L,W,cell,up=.9,droop=1.1,seg=5,ao=(.5,1.),wind=.5,rnd=.5,fold=.18,twist=0.,flag=1.):
  """一片大叶子：从 o 往 d 方向拱出去再垂下来，中间有折；cell 的下边是叶柄"""
  d=nz(V(d[0],0,d[2])); sd=V(-d[2],0,d[0]); P=[];U=[];C=[]; u0,v0,u1,v1=cell
  for j in range(seg+1):
    t=j/seg; x=L*t*(1-.18*t*t); y=L*(up*t-droop*t*t*.62); c=V(*o)+d*x+V(0,y,0); s_=sd*np.cos(twist*t)+V(0,1,0)*np.sin(twist*t)
    for q in(-1,0,1): P.append(c+s_*q*W/2+V(0,abs(q)*fold*W*.5,0)); U.append([(u0,u1)[q>0] if q else (u0+u1)/2,v1+(v0-v1)*t]); C.append([ao[0]+(ao[1]-ao[0])*t-(.08 if q==0 else 0),wind*(.15+t*t),rnd,flag])
  I=[]; [I.extend([[3*j,3*j+3,3*j+1],[3*j+1,3*j+3,3*j+4],[3*j+1,3*j+4,3*j+2],[3*j+2,3*j+4,3*j+5]]) for j in range(seg)]; P=np.array(P); b.add(P,nz(np.array([d[0]*.35,1.,d[2]*.35])),U,C,I)
def hibi(b,p,n,s,k,rnd=.5): card(b,p,n,[.1,1,.05],s,s,HIB[k],nz(V(*n)+V(0,.5,0)),[1,.25,rnd,.0],-s*.12)
def pack(ML,path):
  hd={};bl=[];off=0
  for k,m in ML.items():
    m=m.out() if isinstance(m,B) else m; assert len(m['p'])<65536,k; m['c']=m['c'].copy(); old=np.zeros(len(m['p']),bool)
    for n_ in(CREAM,VERD,VERDD,TEAL,TEALL,TEALD,STEEL,STEELD,COPPER,TERRAL): old|=np.abs(m['u']-np.array(sw(n_))).max(1)<1e-4
    old|=(m['u'][:,0]>=IRON[0]-1e-4)&(m['u'][:,1]>=IRON[1]-1e-4)&(m['u'][:,1]<=IRON[3]+1e-4); m['c'][old&(m['c'][:,3]==0),3]=.2; clay=np.zeros(len(m['p']),bool)
    shin=np.zeros(len(m['p']),bool)
    for n_ in(BRASS,BRASSD): shin|=np.abs(m['u']-np.array(sw(n_))).max(1)<1e-4
    m['c'][shin&(m['c'][:,3]<.05),3]=.46
    for n_ in(TERRA,TERRAL,BRICK): clay|=np.abs(m['u']-np.array(sw(n_))).max(1)<1e-4
    m['c'][clay&(m['c'][:,3]<.25),3]=.36; p=m['p'].astype('<f4').tobytes(); n=np.concatenate([np.clip(np.round(m['n']*127),-127,127),np.zeros((len(m['p']),1))],1).astype('i1').tobytes(); u=np.clip(np.round(m['u']*65535),0,65535).astype('<u2').tobytes(); c=np.clip(np.round(m['c']*255*[.9,1,1,1]),0,255).astype('u1').tobytes(); i=m['i'].astype('<u2').tobytes(); i+=b'\0'*(-len(i)%4)
    hd[k]=[off,len(m['p']),len(m['i'])*3]; q=p+n+u+c+i; bl.append(q); off+=len(q); print(f'{k:9s}',len(m['i']),'tris',np.round(m['p'].min(0),1),np.round(m['p'].max(0),1))
  j=json.dumps(hd).encode(); j+=b' '*(-len(j)%4); open(path,'wb').write(struct.pack('<I',len(j))+j+b''.join(bl)); print('own_models',off)
