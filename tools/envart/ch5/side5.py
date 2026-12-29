#!/usr/bin/env python3
"""第五章支线的道具 → site/models/ch5_env/side5.wasm（和主线的 props5 分开放，互不影响）。跑完直接就是成品：python3 side5.py。
st_s* = 不动的（章节坐标，草坪会自动避开）；note0–6 音符石（从大到小）；pits 七个小坑；pball 花瓣团；blade 叶笛。坐标和 src/level/ch5_side.ts 一致。"""
import os, sys
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
exec(open(D+'/props5.py').read().split('# ==================== 茶亭')[0])      # 借用石头、竹竿、绳子、樱花这些小工具
ML={}; ST={a:K(9) for a in('sroot','sleaf','snest','sstump')}; R0=np.random.default_rng(55); pink=['#f7b6ca','#f3a3bd','#fbd0dc','#ee8fae']
def petal(k,c,r,n,col,a):
  n=nz(np.asarray(n,float)); u=nz(np.cross(n,[.13,1,.21])); v=np.cross(n,u); d=u*np.cos(a)+v*np.sin(a); w=np.cross(n,d); k.poly([np.asarray(c,float)+(d*t+w*y)*r for t,y in((-.5,0),(-.2,.30),(.25,.36),(.48,.16),(.38,0),(.48,-.16),(.25,-.36),(-.2,-.30))],n,PLAIN,col)
def leaf(k,c,L,yaw,pitch,col,curl=.25,wd=.42):
  R=rot(yaw,pitch); k.sheet(lambda u,v:np.asarray(c)+R@np.array([(u-.5)*L*wd*np.sin(pi*min(1,v*.94+.05))**.8,.05*L*abs(u-.5)*2-curl*L*(v-.4)**2,(v-.5)*L]),3,6 if L<.16 else 8,LEAF,col,True,size=(.1,L))
def up(k):
  """最后加的那一块强制朝上（车出来的浅盘子会被当成朝下，背面不画就看不见）"""
  if k.n[-1][:,1].mean()<0: k.n[-1]*=-1
  i=k.i[-1]; p=k.p[-1]; b=i.min(); q=i-b; fn=np.cross(p[q[:,1]]-p[q[:,0]],p[q[:,2]]-p[q[:,0]]); f=fn[:,1]<0; i[f]=i[f][:,::-1]
def bowl(k,c,P,cols,mat=PLAIN,seg=30,R=None,wob=.03,sy=1.,hn=0.):
  """碗形的面（坑、洞）：P=[(半径,高度)…] 从中心往外；没有接缝，边上有一点不圆；法线朝碗口"""
  ss_=lambda a,b,x:np.clip((x-a)/(b-a),0,1); n0=len(P)-1; R=np.eye(3) if R is None else R; t=np.arange(seg)*6.2831853/seg; f=1+wob*np.sin(t*3+k.r.random()*6)+wob*.7*np.sin(t*5+k.r.random()*6); V=[np.array([[0,P[0][1],0]])]; C=[hx(cols[0])[None]]
  for (r,y),q in zip(P[1:],cols[1:]): V.append(np.stack([np.cos(t)*r*f,np.full(seg,y),np.sin(t)*r*f*sy],1)); C.append(np.tile(hx(q),(seg,1)))
  if hn: pf=max(p[0] for p in P); ph=k.r.random(3)*6; V=[V[0]]+[v+np.stack([0*t,hn*ss_(.55,.8,p[0]/pf)*(np.sin(t*4+ph[0])*.5+np.sin(t*7+ph[1])*.35+k.r.uniform(-.4,.4,seg))*(1 if q<n0-1 else 0),0*t],1) for q,(v,p) in enumerate(zip(V[1:],P[1:]))]
  V=np.concatenate(V); C=np.concatenate(C)*k.r.uniform(.95,1.05,(len(V),1)); n=len(P)-1; I=[[0,1+(j+1)%seg,1+j] for j in range(seg)]
  for q in range(n-1): o=1+q*seg; I+=sum([[[o+j,o+(j+1)%seg,o+seg+j],[o+(j+1)%seg,o+seg+(j+1)%seg,o+seg+j]] for j in range(seg)],[])
  I=np.array(I); fn=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); N=np.zeros_like(V); [np.add.at(N,I[:,j],fn) for j in range(3)]; N=nz(N); k.raw(V@R.T+np.asarray(c,float),N@R.T,V[:,[0,2]],I,[1,1,1],mat); k.c[-1][:,:3]=np.clip(C,0,1); return k
# ---- 音符石：河滩上磨圆的石头，嵌一朵樱花；边上的小点一共 1–7 个，和从大到小的顺序一样 ----
RR=[.44,.41,.38,.35,.32,.29,.26]
for i,r in enumerate(RR):
  k=K(300+i); rock(k,(0,.03,0),(r*1.04,.125,r*.98),['#9c958a','#a39b8e','#968f86','#a8a093','#9f9789','#a69f95','#aba392'][i],20,i*5+3,flat=.72); k.m[-1][:,1]=0; y=.122
  k.lathe([(0,y+.001),(r*.60,y+.001),(r*.64,y-.004)],STONE,'#77706a',26); blossom(k,(0,y+.006,0),r*.50,(0,1,0),'#ffc2d4',PLAIN,1.,'#ffe08a',.3)
  for j in range(i+1): a=pi/2+(j-i/2)*.40; k.poly([np.array([np.cos(a)*r*.77,y+.004,np.sin(a)*r*.77])+np.array([np.cos(q),0,np.sin(q)])*max(.019,r*.055) for q in np.arange(9)*.698],(0,1,0),PLAIN,'#ffd98a',1.)
  ML[f'note{i}']=fin(k,None)
# ---- 七个小坑：湿土，边上一圈小石子 ----
k=K(320)
for i,r in enumerate(RR):
  a=pi*(1-i/6); c=np.array([np.cos(a)*3.05,0,-1+np.sin(a)*3.05]); 0 and bowl(k,c+[0,.078,0],[(0,.004),(r*.45,.006),(r*.80,.014),(r*.94,.024),(r*1.00,.032),(r*1.06,.020),(r*1.12,-.002),(r*1.16,-.02)],['#6f6253','#75685a','#84786a','#94897b','#a2988b','#aaa195','#b0a89d','#b0a89d'],wob=.05,hn=.014)      # 坑本身画在砂面上（ch5_sakura.ts 的 sand），这里只放坑边的小石子
  n=int(r*13)
  for j in range(n): b=j/n*6.283+R0.uniform(-.1,.1); q=R0.uniform(.030,.055); rock(k,c+[np.cos(b)*r*(1.06+.10*((j*7)%5)/5),.070,np.sin(b)*r*(1.06+.10*((j*7)%5)/5)],(q,q*.62,q*R0.uniform(.8,1.2)),['#a29c90','#8f8b84','#b3aa9a'][j%3],7,int(R0.integers(999)))
ML['pits']=fin(k,None)
# ---- 开头的老树根：两条粗根拱起来，中间一道黑黑的缝 ----
k=K(330); BK='#6d5546'
def groot(P,r0,r1,n=16,s=9):
  P=np.asarray(P,float); t=np.linspace(0,1,len(P)); u=np.linspace(0,1,n); C=CS5(t,P)(u); C+=np.stack([.02*np.sin(u*17+r0*50),.015*np.sin(u*23),.02*np.cos(u*19)],1); k.tube(C,r0+(r1-r0)*u+.012*np.sin(u*21),BARK,BK,s,caps=(1,1))
groot([[-.95,-.12,-.55],[-.60,.42,-.30],[-.10,.92,-.16],[.12,1.02,-.20],[.62,.60,-.10],[.98,.02,.24],[1.35,-.12,.42]],.17,.09); groot([[-1.10,-.10,.10],[-.66,.26,.05],[-.38,.62,-.10],[.06,.80,-.32],[.5,.86,-.42],[.95,.40,-.55],[1.15,-.1,-.7]],.13,.08); groot([[-.55,.45,-.26],[-.62,.30,.10],[-.80,.06,.44],[-1.05,-.10,.70]],.09,.04); groot([[.55,.66,-.12],[.60,.34,.16],[.52,.08,.42],[.62,-.08,.72]],.08,.035); groot([[.1,1.0,-.2],[.05,.7,-.42],[-.1,.3,-.62],[-.2,-.1,-.9]],.15,.12)
bowl(k,(0,.36,.16),[(0,-.74),(.16,-.71),(.29,-.58),(.37,-.38),(.42,-.18),(.45,-.02),(.52,.05)],['#4b382c','#4f3b2e','#5e4636','#745843','#8a6a4e','#84664a','#6d7a3c'],MOSS,24,rot(0,pi/2-.10),.07)      # 根底下的小洞：真有内壁，越往里越暗
for q in range(16): x=R0.uniform(-.30,.30); petal(k,(x,.045+.10*x*x,R0.uniform(-.30,.30)),.05,(R0.uniform(-.25,.25),1,R0.uniform(-.25,.25)),pink[q%4],q*1.9)
k.ball((0,.16,-1.06),(.86,.66,.52),MOSS,'#6b7f3a',18); k.ball((.86,.08,-.60),(.44,.42,.50),BARK,'#6a5242',12); [rock(k,(x,y,z),(q,q*.8,q),'#7d7c70',9,j+90) for j,(x,y,z,q) in enumerate(((-.95,.03,-.30,.20),(-1.12,.02,-.62,.26),(-.80,.10,-.72,.30)))]; [k.ball((x,y,z),(q,q*.62,q*.9),MOSS,'#647a38',10) for x,y,z,q in ((-.78,.20,-.62,.26),(-.98,.13,-.40,.17),(-.70,.34,-.50,.20))]
t_=np.linspace(-1.05,pi+1.05,36); L_=np.stack([np.cos(t_)*(.49+.035*np.sin(t_*5)+.02*np.sin(t_*11)),.36+np.sin(t_)*(.45+.03*np.sin(t_*4+1)),.20+.05*np.sin(t_*3)],1); k.tube(L_,.075+.028*np.sin(t_*6+1)+.014*np.sin(t_*15),BARK,BK,8)      # 洞口一圈厚厚的老皮，不是薄薄一片
for j,(a,l) in enumerate(((.5,.30),(1.1,.22),(2.3,.26),(2.8,.34))): p=np.array([np.cos(a)*.47,.36+np.sin(a)*.43,.22]); k.tube([p,p+[np.cos(a)*-.05,-l*.5,.05],p+[np.cos(a)*-.09,-l,.02]],[.022,.014,.005],BARK,BK,5)      # 垂下来的小须根
for q in range(7): a=R0.uniform(-1,1); rock(k,(a*.95,.0,.32+R0.uniform(-.1,.25)),(R0.uniform(.06,.13),.05,R0.uniform(.06,.11)),seed=q+60)
for q in range(9): x=R0.uniform(-.7,.6); k.ball((x,.44+.50*(1-(x/.8)**2)+.05,-.2+R0.uniform(-.05,.05)),(R0.uniform(.07,.13),.035,R0.uniform(.06,.10)),MOSS,'#6f8a3a',9)
for q in range(26): petal(k,(R0.uniform(-1,1),.028,R0.uniform(-.1,.75)),.05,(R0.uniform(-.2,.2),1,R0.uniform(-.2,.2)),pink[q%4],q*2.1)
place('sroot',k,(-5.05,44.6),R=rot(pi/2))
# ---- 叶子堆 ----
k=K(340); k.ball((0,-.05,0),(.46,.12,.40),PLAIN,'#6e573a',18)
for q in range(270):
  a=q*2.4; r=.60*np.sqrt(q/270)*R0.uniform(.9,1.1); h=.02+.125*max(0,1-(r/.60)**2)**.8*R0.uniform(.60,1.15); leaf(k,(np.cos(a)*r,h,np.sin(a)*r*.86),R0.uniform(.095,.15),R0.uniform(0,6.28),R0.uniform(-.34,.34),['#8a6238','#7c7440','#99703f','#6d7a3f','#8c7446','#6b5236','#a5814c'][q%7],R0.uniform(.1,.6))
for q in range(80): a=q*2.4+.4; r=.56+.62*R0.random()**1.8; leaf(k,(np.cos(a)*r,.018,np.sin(a)*r*.9),R0.uniform(.085,.125),a*2,R0.uniform(-.06,.06),['#a5814c','#8a8f4c','#8a6238'][q%3],.15)
leaf(k,(.05,.21,.08),.24,.6,-.25,'#b6e36a',.35)
place('sleaf',k,(-18.6,-5.6))
# ---- 鼓肚兽宝宝的窝：细枝和干草绕成一圈，底下铺花瓣，背后三根弯枝开着花，像一顶小棚 ----
k=K(350)
for q in range(84):
  a0=R0.uniform(0,6.283); w=R0.uniform(.5,1.35); t=np.linspace(0,1,8); ph=R0.uniform(0,6.28); rr=.96+.15*np.cos(ph+t*R0.uniform(-3,3)); yy=.17+.15*np.sin(ph+t*R0.uniform(-3,3)); a=a0+t*w; th=q%3; k.tube(np.stack([np.cos(a)*rr,np.maximum(yy,.02),np.sin(a)*rr],1),R0.uniform(.013,.028) if th else R0.uniform(.022,.036),THATCH if th==1 else WOOD,['#7b5b41','#b7985f','#927050'][th],5 if th else 6)
k.lathe([(1.10,-.03),(1.09,.04),(1.04,.10),(.95,.15)],THATCH,['#7d7440','#7b6a42','#7a6040','#7a6040'],28) if False else k.lathe([(1.08,-.03),(1.08,.04),(1.03,.10),(.95,.15)],PLAIN,['#34281b','#3a2c1e','#433321','#4a3926'],28); k.lathe([(0,.075),(.5,.08),(.82,.13),(.95,.20),(1.04,.17),(1.13,.06)],THATCH,['#a88a56','#a88a56','#96794c','#8a6e46','#6a543a','#4a392a'],24); up(k); R9=np.random.default_rng(905)
for q in range(46):      # 外壁再绕一层真枝条：粗细、深浅都不一样，盖住里面那层光面
  a0=q*2.4+R9.uniform(-.3,.3); w=R9.uniform(.45,1.05)*(1 if q%3 else -1); t=np.linspace(0,1,8); a=a0+t*w; y0=.015+.150*((q*7)%46)/46; tl=R9.uniform(-.05,.05); rr=1.135-.42*np.maximum(0,y0-.05)+.018*np.sin(t*9+q)+.05*np.maximum(0,np.abs(t*2-1)-.8)*(q%4==0); k.tube(np.stack([np.cos(a)*rr,np.clip(y0+tl*(t-.5)*2+.010*np.sin(t*7+q),.012,.24),np.sin(a)*rr],1),R9.uniform(.016,.030)*np.linspace(1,.55,8),WOOD if q%4 else BARK,['#6e5038','#8a6a4a','#5a412d','#a07c50','#7a5a3e'][q%5],6)
for q in range(170): r=.82*np.sqrt(R0.random()); a=R0.uniform(0,6.28); petal(k,(np.cos(a)*r,.105+.045*(r/.82)**2+R0.uniform(0,.03),np.sin(a)*r),R0.uniform(.055,.085),(R0.uniform(-.45,.45),1,R0.uniform(-.45,.45)),pink[q%4],q*1.7)
for q in range(11): a=q*.571+.2; leaf(k,(np.cos(a)*(1.19 if q%3 else 1.24),.022 if q%3 else .012,np.sin(a)*(1.19 if q%3 else 1.24)),.13 if q%3 else .15,-a+R0.uniform(-.5,.5),.32 if q%3 else .02,['#7fa048','#8fb052','#6b8f3e'][q%3],.3)
for q in range(7): a=q*.9+.1; k.ball((np.cos(a)*1.12,.05,np.sin(a)*1.12),(.13,.05,.11),MOSS,'#71893c',9)
for j,(x0,top,x1) in enumerate(((-1.02,1.42,.55),(.98,1.50,-.45),(-.10,1.62,.10))):
  P=CS5([0,.35,.7,1],[[x0,-.05,-.72-.1*j],[x0*.92,.75,-.86],[x0*.35+x1*.4,top,-.52+.12*j],[x1,top*.80,.02+.12*j]])(np.linspace(0,1,15)); k.tube(P,np.linspace(.042,.012,15),BARK,'#6b5346',7)
  for q in range(4,15):
    for z in range(2 if q<8 else 3): o=nz(R0.normal(size=3)+[0,.5,.2])*R0.uniform(.05,.12); d=P[q]+o; k.tube([P[q],d],.006,BARK,'#6b5346',4); blossom(k,d,R0.uniform(.058,.085),nz(o+[0,.1,.35]),pink[(q+z)%4],PLAIN,0,'#d9657f',q)
    if q%3==0: leaf(k,P[q]+[0,.03,.05],.13,q,.3,'#a7b85a',.2)
place('snest',k,(-10.6,-83.2),.05)
# ---- 派派放哨站的圆木片：年轮朝上，边上两截木头 ----
k=K(360); k.lathe([(.46,-.03),(.475,.02),(.455,.045)],BARK,'#6f5545',22); k.lathe([(r,.045+.001*(j%2)) for j,r in enumerate(np.linspace(0,.455,10))],WOOD,['#c49a69','#b4875a']*5,22); up(k)
k.cyl([.52,.10,-.30],[.95,.10,-.02],.10,.095,BARK,'#6f5545',11,capcol='#c49a69',capmat=WOOD); k.cyl([.66,.25,-.26],[.86,.27,-.08],.075,.07,BARK,'#7a5d4a',10,capcol='#c49a69',capmat=WOOD); k.ball((.70,.19,-.16),(.12,.03,.08),MOSS,'#6f8a3a',9)
for q in range(8): a=q*.8; petal(k,(np.cos(a)*.34,.052,np.sin(a)*.32),.05,(0,1,0),pink[q%4],q*2.)
place('sstump',k,(-6.9,-81.0),.055)
# ---- 花瓣团、叶笛 ----
k=K(370); k.ball((0,0,0),.095,PLAIN,'#f3a3bd',12)
for q in range(90): z=1-2*(q+.5)/90; a=q*2.39996; n=np.array([np.sqrt(1-z*z)*np.cos(a),z,np.sqrt(1-z*z)*np.sin(a)]); petal(k,n*.10,.062,n+R0.normal(0,.35,3),pink[q%4],q)
ML['pball']=fin(k,None); k=K(371); leaf(k,(0,0,0),.21,pi/2,0,'#a6dd5c',.2,.46); ML['blade']=k.out(); ML['blade']['c'][:,3]=1
for a,v in ST.items(): ML['st_'+a]=v.out()
save(os.path.join(D,'../../../site/models/ch5_env/side5.wasm'),ML)
