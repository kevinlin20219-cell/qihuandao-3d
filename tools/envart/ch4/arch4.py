"""第四章的房子：大穹顶、门厅、花圃和种子库的玻璃墙、栈桥、铺地。坐标直接用第四章局部坐标（米），所以每个模型都摆在原点。
g 开头的是玻璃（每块一个四边形，uv 0..1，随机数在 B 通道），游戏里用自己的玻璃材质画。"""
from kit4 import *
CX,CZ,R0,Y0,HH=-5.2,3.,29.5,7.,10.5; HOLES=((-10.6,7.,6.1),(-22.8,-6.6,5.4),(9.5,15.,3.5))   # 破洞：(x, z, 半径)，第一个是正对苗床的大洞
rg=np.random.default_rng
def pol(a,r): return V(CX+np.cos(a)*r,0,CZ+np.sin(a)*r)
def dp(a,t): return pol(a,R0*np.cos(t*np.pi/2))+V(0,Y0+HH*np.sin(t*np.pi/2),0)
def nd(a,t): return nz(V(np.cos(a)*np.cos(t*np.pi/2)*HH,R0*np.sin(t*np.pi/2)*1.6,np.sin(a)*np.cos(t*np.pi/2)*HH))
def pane(g,P,r,n=None,brk=.07,ao=1.,shard=False):
  """一块玻璃：偶尔缺一块，或者只剩边上几片碎的"""
  P=[V(*p) for p in P]
  if r.random()<brk:
    return                                                               # 缺了的就干净地空着：碎玻璃片远看像模型缺面
    if r.random()<.45 and not shard: return
    c=sum(P)/4
    for i in range(4):
      if r.random()<(.04 if shard else .35): continue
      a,b=P[i],P[(i+1)%4]; q=(a+b)/2+(c-(a+b)/2)*r.uniform(.45 if shard else .25,1.05 if shard else .75)+(b-a)*r.uniform(-.3,.3); T=np.array([a,b,q]); m=nz(np.cross(b-a,q-a)); g.add(T,m,[(0,1),(1,1),(.5,.4)],[ao,0,r.random(),0],[[0,1,2]])
      for e in(a,b): w=nz((a+b)/2-(e+q)/2)*.045; g.add([e,q,q+w,e+w],m,np.tile((-2.,0.),(4,1)),[ao,0,.5,0],[[0,1,2],[0,2,3]])   # uv.x = -2：断口的亮边
    return
  quad(g,P,n,(0,0,1,1),ao=ao,rnd=r.random())
inhall=lambda p:abs(p[0])<5.45 and p[2]>24
EXB=(41,42)   # 圆墙 48 间里的这两间是北边的出口，正对出口小路
def dome():
  b=B(); g=B(); r=rg(4); K=48; A=np.arange(K+1)*2*np.pi/K+.0; LV=np.linspace(0,.9025,10); inH=lambda p,k=1.:any(np.hypot(p[0]-x,p[2]-z)<R_*k for x,z,R_ in HOLES)
  for k in range(K):
    a0,a1,am=A[k],A[k+1],(A[k]+A[k+1])/2; p0,p1,pm=pol(a0,R0),pol(a1,R0),pol(am,R0); hall=inhall(pm) or (inhall(p0) and inhall(p1)); ex=k in EXB; dn=nz(pm-V(CX,0,CZ))
    if k==43: a0=np.radians(324.30); p0=pol(a0,R0); pm=(p0+p1)/2
    if k==40: a1=np.radians(305.70); p1=pol(a1,R0); pm=(p0+p1)/2
    if not hall:
      L=np.linalg.norm(p1-p0); ry=np.arctan2(-(p1-p0)[2],(p1-p0)[0]); top=2.55 if ex else .95
      boxc(b,pm+V(0,top/2-.2,0),(L+.05,top+.4,.42),BRK,ry=ry); boxc(b,pm+V(0,top+.05,0),(L+.12,.12,.56),STN,ry=ry)
      ys=(1.0,3.05,5.05)
      if not ex:
        for m in(1/3,2/3): q=p0+(p1-p0)*m; bar(b,q+V(0,1,0),q+V(0,6.53,0),.06,.09,up=dn)
        for y in ys[1:]: bar(b,p0+V(0,y,0),p1+V(0,y,0),.07,.09)
        for j in range(7):                                                # 每一间顶上一道圆拱
          f=lambda u:p0+(p1-p0)*(.5-.5*np.cos(u*np.pi))+V(0,5.15+1.45*np.sin(u*np.pi),0); bar(b,f(j/7),f((j+1)/7),.09,.10,up=dn,caps=False)
        for m in range(3):
          u0,u1=m/3,(m+1)/3; q0,q1=p0+(p1-p0)*u0,p0+(p1-p0)*u1
          for y0,y1 in((1.0,3.05),(3.05,5.05),(5.05,6.9))[:2 if k in(40,43) else 3]: pane(g,[q0+V(0,y0,0),q1+V(0,y0,0),q1+V(0,y1,0),q0+V(0,y1,0)],r,dn,.0,shard=r.random()<0)
    if k in(40,43): qe=p1 if k==40 else p0; bar(b,qe+V(0,1,0),qe+V(0,6.20,0),.14,.16,up=dn); boxc(b,qe+V(0,5.18,0),(.26,.10,.26),IRON,ry=-am,m=2.)
    a0,a1=A[k],A[k+1]; p0,p1=pol(a0,R0),pol(a1,R0)
    if not(inhall(p0)) and k not in(41,42,43): bar(b,p0+V(0,.9,0),p0+V(0,7,0),.24,.24,up=dn); boxc(b,p0+V(0,6.55,0),(.36,.16,.36),IRON,ry=-a0,m=2.); boxc(b,p0+V(0,1.15,0),(.36,.3,.36),IRON,ry=-a0,m=2.)
    if not ex: bar(b,p0+V(0,7.05,0),p1+V(0,7.05,0),.5,.34,cell=IRON); bar(b,p0+dn*.12+V(0,7.28,0),p1+dn*.12+V(0,7.28,0),.62,.10); rod(b,p0+dn*.3+V(0,7.3,0),p0+dn*.3+V(0,7.95,0),.045,CREAM,6,r1=.012,caps=False); blob(b,p0+dn*.3+V(0,7.62,0),(.09,.09,.09),BRASS,1,8,6)
    # 弧顶：主肋 24 根、细肋 24 根，九圈横杆；破洞那里肋断了几根
    main=k%2==0
    for j in range(9):
      if not main and j>=6: break
      p,q=dp(a0,LV[j]),dp(a0,LV[j+1])
      if k==42 and j==0: continue                                         # 出口石拱正中不垂铁肋下来
      if inH((p+q)/2,.93) and k!=20: 
        d=q-p; w_=.24 if main else .12
        if not inH(p,.93): bar(b,p,p+d*.32,w_,w_*1.3,up=nd(a0,LV[j])); bar(b,p+d*.32,p+d*r.uniform(.45,.65)+V(r.normal(0,.4),-r.uniform(.9,2.1),r.normal(0,.4)),w_*.9,w_*1.1,up=nd(a0,LV[j]))
        elif not inH(q,.93): bar(b,q,q-d*.30,w_,w_*1.3,up=nd(a0,LV[j])); bar(b,q-d*.30,q-d*r.uniform(.40,.6)+V(r.normal(0,.4),-r.uniform(.8,1.9),r.normal(0,.4)),w_*.9,w_*1.1,up=nd(a0,LV[j]))
        continue
      bar(b,p,q,.30 if main else .10,.38 if main else .14,up=nd(a0,LV[j]),caps=False)
    for j in range(1,10):
      p,q=dp(a0,LV[j]),dp(a1,LV[j])
      if inH((p+q)/2,.95): continue
      big=j%3==0 or (ex and j==1); bar(b,p,q,.24 if big else .10,.28 if big else .12,up=nd(a0,LV[j]),caps=False)
    for j in range(9):
      if j>=6 and not main: continue
      b1=a1 if j<6 else A[k+2]; P=[dp(a0,LV[j]),dp(b1,LV[j]),dp(b1,LV[j+1]),dp(a0,LV[j+1])]; m=sum(P)/4
      if inH(m,.98) or (ex and j==0): continue
      pane(g,P,r,nd((a0+b1)/2,(LV[j]+LV[j+1])/2),.0,shard=False)
  # 顶上的小亭子
  yt=Y0+HH*np.sin(.9025*np.pi/2); rt=R0*np.cos(.9025*np.pi/2)
  for k in range(12):
    a0,a1=k*np.pi/6,(k+1)*np.pi/6; p0,p1=pol(a0,rt),pol(a1,rt); bar(b,p0+V(0,yt+.1,0),p1+V(0,yt+.1,0),.4,.36,cell=IRON); bar(b,p0+V(0,yt,0),p0+V(0,yt+2.1,0),.14); bar(b,p0+V(0,yt+2.1,0),p1+V(0,yt+2.1,0),.34,.2,cell=IRON); q0,q1=pol(a0,.5),pol(a1,.5); bar(b,p0+V(0,yt+2.15,0),q0+V(0,yt+4.0,0),.10,.14); 
    for u in(.45,): bar(b,p0*(1-u)+q0*u+V(0,yt+2.15+1.85*u,0),p1*(1-u)+q1*u+V(0,yt+2.15+1.85*u,0),.07)
    pane(g,[p0+V(0,yt+.2,0),p1+V(0,yt+.2,0),p1+V(0,yt+2,0),p0+V(0,yt+2,0)],r,None,.2); pane(g,[p0+V(0,yt+2.2,0),p1+V(0,yt+2.2,0),q1+V(0,yt+4,0),q0+V(0,yt+4,0)],r,None,.2)
  lathe(b,[(.62,yt+3.9),(.62,yt+4.1),(.34,yt+4.3),(.16,yt+4.7),(.30,yt+5.0),(.36,yt+5.25),(.22,yt+5.55),(.05,yt+6.4),(0,yt+6.9)],12,BRASS,o=(CX,0,CZ))
  # 十二根细铁柱托着穹顶（只立在走不到的地方）
  for k in range(16):
    a=k*np.pi/8+.2; p=pol(a,20.5); x,z=p[0],p[2]
    if any(x0-.7<x<x1+.7 and z0-.7<z<z1+.7 for x0,x1,z0,z1 in((-5.4,5.4,25,37),(-17,-11,18,30),(-17,-14,-12,18),(-17,8,-24,-12),(-11,14,-9,24),(14,24,-4,8),(-11,-5,26,30),(8,18,-21,-15))): continue
    h=Y0+HH*np.sqrt(1-(20.5/R0)**2); lathe(b,[(.42,-.2),(.42,.35),(.26,.5),(.17,.9),(.14,h-1.6),(.24,h-1.3),(.3,h-1.0)],10,CREAM,o=(x,0,z),ao=.95); lathe(b,[(.15,h*.5-.1),(.24,h*.5),(.15,h*.5+.1)],10,BRASS,o=(x,0,z))
    for s_ in(-1,1):
      for j in range(5): f=lambda u:V(x,h-1.9+1.7*np.sin(u*1.45),z)+V(-np.sin(a),0,np.cos(a))*s_*1.9*(1-np.cos(u*1.45)); bar(b,f(j/5),f((j+1)/5),.07,.09,caps=False)
  return b,g
def gwall(b,g,x0,z0,x1,z1,y=0.,h=2.75,r=None,brk=.08,ends=(1,1),plinth=.45,cap=True,s0=VERDD,s1=VERDD,arch=None,arcs=True,shift=0.):
  """花圃里的矮玻璃墙：砖脚、石压顶、两米一根铁柱、上面一圈小拱"""
  p0,p1=V(x0,y,z0),V(x1,y,z1); L=np.linalg.norm(p1-p0); d=(p1-p0)/L; nrm=V(-d[2],0,d[0]); n=max(1,int(round(L/2.0))); ry=np.arctan2(-d[2],d[0]); s=L/n; T=[s*i for i in range(n+1)]
  if arch is not None: T[arch]+=shift; T[arch+1]+=shift          # 开拱的那一间左右挪一点，正好对着机器人
  boxc(b,(p0+p1)/2+V(0,plinth/2-.06,0),(L,plinth+.12,.26),BRK,ry=ry); boxc(b,(p0+p1)/2+V(0,plinth+.03,0),(L+.04,.09,.36),STN,ry=ry)
  for i in range(n+1):
    if (i==0 and not ends[0]) or (i==n and not ends[1]): continue
    q=p0+d*T[i]; bar(b,q+V(0,plinth,0),q+V(0,h,0),.13,.13,s=s0,up=nrm); (lathe(b,[(.085,h+.06),(.095,h+.09),(.055,h+.12),(.075,h+.16),(.092,h+.21),(.075,h+.265),(.030,h+.30),(0,h+.345)],10,BRASS,o=(q[0],q[1],q[2])) if i%3==0 else boxc(b,q+V(0,h+.085,0),(.17,.05,.17),IRON,ry=ry)); boxc(b,q+V(0,plinth+.16,0),(.2,.2,.2),IRON,ry=ry,faces='xXzZ')
  for u0,u1 in([(0,n)] if arch is None else [(0,arch),(arch+1,n)]): bar(b,p0+d*T[u0]+V(0,h,0),p0+d*T[u1]+V(0,h,0),.17,.14,s=s0); bar(b,p0+d*T[u0]+V(0,h-.52,0),p0+d*T[u1]+V(0,h-.52,0),.06,.07,s=s1)
  if arch is not None and arcs:                                             # 这一间不要横梁：两根柱子接高，上面一道圆拱，拱顶一颗铜球
    a,c=p0+d*T[arch],p0+d*T[arch+1]; m=(a+c)/2
    for q in(a,c): bar(b,q+V(0,h-.1,0),q+V(0,h+.42,0),.15,.15,s=s0,up=nrm); boxc(b,q+V(0,h+.40,0),(.26,.09,.26),IRON,ry=ry)
    for R_,w_ in((s/2,.15),(s/2-.17,.05)):
      for j in range(14): f=lambda u:m+d*(-np.cos(u*np.pi)*R_)+V(0,h+.42+np.sin(u*np.pi)*R_*.96,0); bar(b,f(j/14),f((j+1)/14),w_,w_,s=s0 if w_>.1 else s1,up=nrm,caps=False)
    blob(b,m+V(0,h+.42+s/2*.96+.16,0),(.10,.13,.10),BRASS,1,8,6)
  for i in range(n):
    if i==arch: pane(g,[p0+d*T[i]+V(0,plinth+.07,0),p0+d*T[i+1]+V(0,plinth+.07,0),p0+d*T[i+1]+V(0,h-.1,0),p0+d*T[i]+V(0,h-.1,0)],r,nrm,0.); continue
    a,c=p0+d*T[i],p0+d*T[i+1]; m=(a+c)/2; bar(b,m+V(0,plinth,0),m+V(0,h-.5,0),.045,.06,s=s1,up=nrm)
    for hs in(0,1):
      e0,e1=(a,m) if hs==0 else (m,c)
      for j in range(4): f=lambda u:e0+(e1-e0)*(.5-.5*np.cos(u*np.pi))+V(0,h-.5+.40*np.sin(u*np.pi),0); bar(b,f(j/4),f((j+1)/4),.045,.05,s=s1,up=nrm,caps=False)
      pane(g,[e0+V(0,plinth+.07,0),e1+V(0,plinth+.07,0),e1+V(0,h-.5,0),e0+V(0,h-.5,0)],r,nrm,brk)
def hall():
  b=B(); g=B(); r=rg(9); ys=3.0; Rv=5.12; cr=lambda u,z,k=1.:V(-Rv*k*np.cos(u*np.pi),ys+Rv*k*np.sin(u*np.pi)*1.0,z)
  gwall(b,g,5.1,26,5.1,36,r=r); gwall(b,g,-5.1,29.7,-5.1,36,r=r); gwall(b,g,-5.1,26,5.1,26,r=r,arch=2,arcs=False,shift=-.76)
  for x in(-5.1,5.1):
    bar(b,(x,2.95,26),(x,2.95,36.1),.34,.24,cell=IRON)
    for z in np.arange(26,36.1,2): bar(b,(x,2.7,z),(x,3,z),.2)
  N=12; Z=np.linspace(26,36.1,6)
  for i,z in enumerate(Z):
    n9=N*3 if i in(0,5) else N*2
    for j in range(n9): bar(b,cr(j/n9,z),cr((j+1)/n9,z),.13 if i in(0,5) else .10,.2 if i in(0,5) else .15,up=cr((j+.5)/n9,z)-V(0,ys,z),caps=False)
  for j in range(1,N): bar(b,cr(j/N,26),cr(j/N,36.1),.06 if j!=N//2 else .16,.08 if j!=N//2 else .2,up=cr(j/N,0)-V(0,ys,0))
  for i in range(5):
    for j in range(N): 
      m=cr((j+.5)/N,(Z[i]+Z[i+1])/2)
      if np.hypot(m[0]-CX,m[2]-CZ)<R0-1.5 and m[1]>7.2: pass
      pane(g,[cr(j/N,Z[i+1]),cr((j+1)/N,Z[i+1]),cr((j+1)/N,Z[i]),cr(j/N,Z[i])],r,nz(m-V(0,ys,m[2])),.0,shard=r.random()<.22)
  for z,s_ in((26,-1),(36.1,1)):                                          # 两头的扇形窗
    [bar(b,(k*Rv,ys,z),(k*1.0-.76,ys,z),.10,.10,s=TEALD) for k in(-1,1)] if s_<0 else None
    y0=ys if s_<0 else 3.95
    for j in range(1,8): a=j/8*np.pi; e=V(-np.cos(a)*Rv*.99,ys+np.sin(a)*Rv*.99,z); o=V(-np.cos(a)*1.7,ys+max(.75,np.sin(a)*1.7),z) if s_>0 else V(-np.cos(a)*1.0-.76,ys+np.sin(a)*1.0,z); bar(b,o,e,.06,.07,up=(0,0,1))
    for k,Rm in((0,1.0),(1,3.1)) if s_<0 else ((1,3.3),):
      for j in range(14): u=j/14*np.pi; w=(j+1)/14*np.pi; x9=-.76 if Rm==1. else 0.; bar(b,V(-np.cos(u)*Rm+x9,ys+np.sin(u)*Rm,z),V(-np.cos(w)*Rm+x9,ys+np.sin(w)*Rm,z),.07,.08,up=(0,0,1),caps=False)
    for j in range(8):
      a0,a1=j/8*np.pi,(j+1)/8*np.pi; f=lambda a,R_:V(-np.cos(a)*R_-(.76 if R_==1. else 0.),ys+np.sin(a)*R_,z); r0=1.0 if s_<0 else 2.1
      for q0,q1 in((r0,3.2),(3.2,5.05)): pane(g,[f(a1,q0),f(a0,q0),f(a0,q1),f(a1,q1)],r,V(0,0,s_),.10)
  # 正门：砖墩、石柱、圆拱门头、一块刻着小苗的铜牌
  for s_ in(-1,1):
    boxc(b,(s_*3.45,.42,36.14),(3.3,.96,.34),BRK); boxc(b,(s_*3.45,.93,36.14),(3.4,.1,.46),STN); 
    for x in(2.75,3.95): bar(b,(s_*x,.95,36.1),(s_*x,3.0,36.1),.09)
    bar(b,(s_*1.75,2.95,36.1),(s_*5.1,2.95,36.1),.12)
    for x0,x1 in((1.75,2.75),(2.75,3.95),(3.95,5.05)): pane(g,[V(s_*x0,.98,36.1),V(s_*x1,.98,36.1),V(s_*x1,2.95,36.1),V(s_*x0,2.95,36.1)],r,V(0,0,1),.05)
    boxc(b,(s_*1.86,1.5,36.18),(.42,3.3,.5),STN,m=.55); boxc(b,(s_*1.86,3.22,36.2),(.58,.2,.66),STN); boxc(b,(s_*1.86,.14,36.2),(.58,.4,.66),STN); boxc(b,(s_*5.18,1.7,36.14),(.5,3.6,.5),BRK); boxc(b,(s_*5.18,3.56,36.14),(.64,.16,.64),STN); fin4(b,(s_*5.18,3.62,36.14),1.)
  for j in range(9):                                                      # 门头石拱
    u,w=j/9*np.pi,(j+1)/9*np.pi; f=lambda a,R_:V(-np.cos(a)*R_,3.30+np.sin(a)*R_*.62,0); a_=V(0,0,36.42); c_=V(0,0,35.98); k_=.94 if j%2 else 1.04; quad(b,[f(w,1.62)+a_,f(u,1.62)+a_,f(u,2.12)+a_,f(w,2.12)+a_],V(0,0,1),STN,ao=k_); quad(b,[f(u,2.12)+a_,f(u,2.12)+c_,f(w,2.12)+c_,f(w,2.12)+a_],nz(f((u+w)/2,1)-V(0,3.3,0)),STN); quad(b,[f(w,1.62)+a_,f(w,1.62)+c_,f(u,1.62)+c_,f(u,1.62)+a_],-nz(f((u+w)/2,1)-V(0,3.3,0)),STN,ao=.6)
  # 门头的铜牌：绳纹边、一圈光芒、中间一棵鼓起来的小苗
  o=V(0,4.50,36.42); th=lambda r_,z:[o+V(np.cos(a)*r_,np.sin(a)*r_,z) for a in np.linspace(0,2*np.pi,37)]; prof=[(.0,.05),(.40,.05),(.42,.10),(.50,.12),(.54,.08),(.55,.0),(.55,-.06)]
  for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
    A_,Z_=th(r0,z0),th(r1,z1); nn=nz(V(0,0,1)*(r1-r0)+V(0,1e-6,0)) if abs(r1-r0)>abs(z1-z0) else None; N0=[nz(V(np.cos(a)*max(.0,z0-z1),np.sin(a)*max(.0,z0-z1),abs(r1-r0)+1e-3)) for a in np.linspace(0,2*np.pi,37)]; b.add(A_+Z_,N0+N0,np.tile(sw(TEALD if r1<.41 else BRASS),(74,1)),[1.,0,.5,0],[t for k in range(36) for t in([k,37+k,k+1],[k+1,37+k,38+k])])
  for k in range(24): a=k*np.pi/12; blob(b,o+V(np.cos(a)*.465,np.sin(a)*.465,.115),(.030,.030,.022),BRASSD,1,8,5)
  for k in range(16): a=k*np.pi/8; d=V(np.cos(a),np.sin(a),0); q=V(-d[1],d[0],0); L=.36 if k%2 else .39; b.add([o+d*.23-q*.014+V(0,0,.056),o+d*.23+q*.014+V(0,0,.056),o+d*L+V(0,0,.056)],(0,0,1),np.tile(sw(BRASS),(3,1)),[1.05,0,.5,0],[[0,1,2],[0,2,1]])
  pipe(b,smooth([o+V(0,-.26,.075),o+V(.01,-.12,.10),o+V(0,.02,.10)],5),.026,LEAFM,8); leaf3(b,o+V(0,-.01,.09),(-.80,.62,0),.30,.20,LEAFM,LEAFL); leaf3(b,o+V(0,-.01,.09),(.80,.62,0),.30,.20,LEAFL,LEAFM); leaf3(b,o+V(0,.0,.09),(.02,1,0),.22,.11,LEAFL,LEAFL); blob(b,o+V(0,-.27,.06),(.13,.045,.05),BRASSD,1,12,6)
  bar(b,(0,3.52,36.2),(0,3.52,36.0),3.3,.22,s=CREAM); 
  for j in range(11): z=26+j*1.01; rod(b,(0,ys+Rv+.08,z),(0,ys+Rv+.62,z),.05,CREAM,6,r1=.012,caps=False); blob(b,(0,ys+Rv+.36,z),(.10,.10,.10),BRASS,1,8,6)
  lathe(b,[(.5,8.1),(.42,8.35),(.18,8.6),(.14,9.0),(.32,9.35),(.36,9.6),(.2,9.95),(.04,10.7),(0,11.0)],12,BRASS,o=(0,0,36.1))
  # 门厅两边到花园篱笆的玻璃侧翼
  for s_ in(-1,1): gwall(b,g,s_*5.5,36.05,s_*10.3,36.05,r=r,brk=.12,plinth=.7,s0=CREAM,s1=CREAM)
  return b,g
def fin4(b,o,k):
  """陶土尖顶：底座、圆肚、铜尖"""
  P=[(.20,0),(.25,.03),(.25,.08),(.17,.12),(.17,.16)]+[(.31*np.sin(t)**.8,.16+.34*(1-np.cos(t))) for t in np.linspace(.62,2.35,9)]+[(.12,.82),(.075,.90)]; lathe(b,[(x*k,y*k) for x,y in P],22,TERRA,o=o); lathe(b,[(x*k,y*k) for x,y in((.085,.88),(.10,.92),(.06,.97),(.045,1.02),(.07,1.06),(.04,1.12),(0,1.22))],14,BRASS,o=o)
def leaf3(b,o,d,L,W,s0,s1,n=(0,0,1)):
  """鼓起来的一片叶子（浮雕用）"""
  o,d,n=V(*o),nz(V(*d)),nz(V(*n)); q=np.cross(n,d); P=[];U=[];C=[]
  for i in range(9):
    t=i/8; w=W*np.sin(np.pi*min(1,t*.93+.05))**.8*(1-.25*t)
    for j in range(5): u=(j-2)/2; P.append(o+d*L*t+q*u*w*.5+n*(.055*W/.2*np.sqrt(max(0,1-u*u))*np.sin(np.pi*min(1,t+.06))+.012*(j==2))); U.append(sw(s0 if j<2 else s1)); C.append([.9 if j==2 else 1.05,0,.5,0])
  P=np.array(P); N_=[nz(n+q*((k%5)-2)/2*.8) for k in range(45)]; b.add(P,N_,U,C,[t for i in range(8) for j in range(4) for t in([i*5+j,i*5+5+j,i*5+j+1],[i*5+j+1,i*5+5+j,i*5+6+j])]); b.add(P,N_,U,C,[t[::-1] for i in range(8) for j in range(4) for t in([i*5+j,i*5+5+j,i*5+j+1],[i*5+j+1,i*5+5+j,i*5+6+j])])
def leafp(b,o,e,w,s):
  o=V(*o); d=V(e[0],e[1],0); L=np.linalg.norm(d); d=d/L; q=V(-d[1],d[0],0); P=[o,o+d*L*.35+q*w*.5,o+d*L,o+d*L*.35-q*w*.5]; b.add(P,(0,0,1),np.tile(sw(s),(4,1)),[1,0,.5,0],[[0,1,2],[0,2,3]]); b.add(P,(0,0,1),np.tile(sw(s),(4,1)),[1,0,.5,0],[[0,2,1],[0,3,2]])
def walls():
  b=B(); g=B(); r=rg(15)
  for q in((-11.1,-9.1,-11.1,24.1),(-11.1,24.1,14.1,24.1),(14.1,-9.1,-11.1,-9.1),(14.1,.5,14.1,-9.1),(14.1,24.1,14.1,3.5),(14.1,-4.1,24.1,-4.1),(24.1,8.1,14.1,8.1),(24.1,-4.1,24.1,8.1)): gwall(b,g,*q,r=r,brk=.09,arch=5 if q[0]==-11.1 and q[1]==24.1 else None,shift=-.54)
  for z in(.5,3.5): boxc(b,(14.1,1.35,z),(.34,2.9,.34),STN,m=.5); boxc(b,(14.1,2.86,z),(.48,.16,.48),STN); fin4(b,(14.1,2.93,z),.74)
  bar(b,(14.1,2.8,.5),(14.1,2.8,3.5),.24,.2,s=VERDD)
  for z,s_ in((.5,-1),(3.5,1)):
    for y,w_,h_ in((2.75,.26,.24),(2.56,.16,.15),(2.24,.17,.17),(.62,.20,.30)): boxc(b,(14.1,y,z+s_*.185),(w_,h_,.05),IRON,m=2.); [rod(b,(14.1+q*w_*.32,y,z+s_*.21),(14.1+q*w_*.32,y,z+s_*.225),.018,BRASSD,6) for q in(-1,1)]
  from plan4 import PLANTERS
  for x0,x1,z0,z1 in PLANTERS:
    cx,cz=(x0+x1)/2,(z0+z1)/2; w,d=x1-x0,z1-z0
    for s_ in(-1,1):
      boxc(b,(cx,.21,cz+s_*(d/2-.11)),(w,.54,.22),BRK); boxc(b,(cx+s_*(w/2-.11),.21,cz),(.22,.54,d-.44),BRK); boxc(b,(cx,.51,cz+s_*(d/2-.11)),(w+.08,.09,.32),STN,m=.8); boxc(b,(cx+s_*(w/2-.11),.51,cz),(.32,.09,d-.5),STN,m=.8)
    quad(b,[V(x0+.2,.44,z1-.2),V(x1-.2,.44,z1-.2),V(x1-.2,.44,z0+.2),V(x0+.2,.44,z0+.2)],V(0,1,0),None,SOIL,.8)
  # 种子库：细铁的人字棚架（没有玻璃，藤爬在上面）
  for x in np.linspace(14.1,24.1,4): 
    e9=x<15 or x>23; [bar(b,(x,2.75,2+s_*6.1),(x,4.7,2),*((.12,.18) if e9 else (.045,.05)),s=VERDD if e9 else TEALD) for s_ in(-1,1)]    # 两头的人字梁粗，中间两道只是细玻璃条
    blob(b,(x,4.86,2),(.09,.12,.09),BRASS,1,8,6)
  bar(b,(13.9,4.74,2),(24.3,4.74,2),.20,.22,s=VERDD); bar(b,(13.8,4.88,2),(24.4,4.88,2),.30,.07,s=TEALD)
  for k in range(20): rod(b,(14.1+k*.526,4.90,2),(14.1+k*.526,5.10,2),.018,BRASS,5,r1=.006,caps=False)     # 屋脊上一排小铜尖
  for s_ in(-1,1): bar(b,(13.85,2.80,2+s_*6.22),(24.35,2.80,2+s_*6.22),.26,.12,s=TEALD)                      # 檐口
  for s_ in(-1,1):
    for i in range(3):
      for u0,u1 in((.0,.5),(.5,1.)): X_=np.linspace(14.1,24.1,4); e_=lambda x,u:V(x,2.82+1.90*u,2+s_*6.1*(1-u)); pane(g,[e_(X_[i],u0),e_(X_[i+1],u0),e_(X_[i+1],u1),e_(X_[i],u1)],r,nz(V(0,6.1,s_*1.95)),.10)
  for s_ in(-1,1):
    pass
  return b,g
RAILS=[(-11,18,-11,26.5),(-11,29.5,-11,30),(-14,18,-11,18),(-14,-12,-14,18),(-14,-12,8,-12),(8,-15,8,-12),(8,-21,12.2,-21),(8,-15,17.4,-15)]
IRONR=[(-17,30,-17,-24),(-11,30,-17,30),(-17,-24,8,-24),(8,-24,8,-21)]
def planks(b,r,x0,x1,z0,z1,alongx,y=3.,w=.29,rows=1):
  """一片木板地：alongx=板子顺着 x；板头参差、偶尔换新板"""
  a0,a1,c0,c1=(z0,z1,x0,x1) if alongx else (x0,x1,z0,z1); n=int(round((a1-a0)/w)); w=(a1-a0)/n; Lr=(c1-c0)/rows
  for i in range(n):
    q=a0+(i+.5)*w; cut=[c0]+[c0+(j+[.28,-.30,.02,-.12,.36][(i*2+j)%5]*r.uniform(.7,1.1))*Lr for j in range(1,rows)]+[c1]   # 板缝错开
    for j in range(rows):
      s0=cut[j]+(.0025 if j else -r.uniform(0,.10)); s1=cut[j+1]-(.0025 if j<rows-1 else -r.uniform(0,.10)); h=y-.035; t=0.; P=((s0,h-t,q),(s1,h+t,q)) if alongx else ((q,h-t,s0),(q,h+t,s1)); beam(b,*P,w+.001,.07,k=int(r.integers(4)),ao=r.uniform(.90,1.04))
  m_=(a0+a1)/2; P=((c0,y-.038,m_),(c1,y-.038,m_)) if alongx else ((m_,y-.038,c0),(m_,y-.038,c1)); beam(b,*P,a1-a0,.07,k=1,ao=.58)   # 板缝底下垫一层暗木色：缝是一条柔的细线，不断成黑点
def rail(b,r,x0,z0,x1,z1,y=3.):
  L=np.hypot(x1-x0,z1-z0); n=max(1,int(round(L/1.9))); P=[V(x0+(x1-x0)*i/n,y,z0+(z1-z0)*i/n) for i in range(n+1)]
  for p in P: h=1.06+r.uniform(-.02,.05); log(b,p-V(0,.25,0),p+V(r.normal(0,.012),h,r.normal(0,.012)),.075,.068,7,seg=1); ring(b,p+V(0,.88,0),.082,.018)
  for a,c in zip(P,P[1:]): d=nz(c-a); log(b,a+V(0,.93,0)-d*.08,c+V(0,.93,0)+d*.08,.052,.048,7); rope(b,a+V(0,.60,0),c+V(0,.60,0),.07,.020); rope(b,a+V(0,.30,0),c+V(0,.30,0),.06,.020)
def irail(b,x0,z0,x1,z1,y=3.):
  L=np.hypot(x1-x0,z1-z0); n=max(1,int(round(L/2.2))); P=[V(x0+(x1-x0)*i/n,y,z0+(z1-z0)*i/n) for i in range(n+1)]; d=nz(P[1]-P[0]); s=L/n; nr=V(-d[2],0,d[0])
  for p in P: bar(b,p-V(0,.3,0),p+V(0,1.2,0),.10,up=nr); lathe(b,[(.075,1.18),(.082,1.21),(.045,1.24),(.062,1.27),(.074,1.315),(.055,1.36),(.02,1.39),(0,1.42)],10,BRASS,o=(p[0],p[1],p[2]))
  for a,c in zip(P,P[1:]):
    bar(b,a+V(0,1.10,0),c+V(0,1.10,0),.10,.07); bar(b,a+V(0,.92,0),c+V(0,.92,0),.035); bar(b,a+V(0,.12,0),c+V(0,.12,0),.05)
    for j in(1,2,4,5): q=a+d*s*j/6; bar(b,q+V(0,.12,0),q+V(0,.92,0),.034,up=nr,caps=False)
    m=(a+c)/2+V(0,.52,0)
    for j in range(12): u,w=j*np.pi/6,(j+1)*np.pi/6; f=lambda t:m+d*np.cos(t)*.30+V(0,np.sin(t)*.30,0); bar(b,f(u),f(w),.035,up=nr,caps=False,s=VERD)
def deckunder(b,r,legs,beams):
  for x,z in legs:
    log(b,(x,-.4,z),(x+r.normal(0,.03),2.8,z+r.normal(0,.03)),.19,.165,8,seg=1); ring(b,V(x,2.45,z),.18,.022); ring(b,V(x,2.50,z),.18,.022); lathe(b,[(.34,-.3),(.34,.16),(.26,.24),(.2,.25)],9,STONEM,o=(x,0,z))
  for p,q in beams: bar(b,p,q,.24,.24,s=2,cell=WOOD,ao=.75)
def under(b,x0,x1,z0,z1,y=2.970): quad(b,[V(x0,y,z1),V(x1,y,z1),V(x1,y,z0),V(x0,y,z0)],V(0,1,0),None,2,.80)
def bridge():
  b=B(); r=rg(21); under(b,-16.95,-11.05,18,29.95); under(b,-16.95,-14.05,-12,18); planks(b,r,-17,-11,18,30,True,rows=2); planks(b,r,-17,-14,-12,18,True)
  for q in RAILS[:4]: rail(b,r,*q)
  for q in IRONR[:2]: irail(b,*(q if q[2]!=-17 or q[0]!=-17 else (-17,30,-17,-12)))
  L=[]; Bm=[]
  for z in range(-9,30,4): L+=[(-16.7,z),(-14.3 if z<18 else -11.3,z)]; Bm.append(((-17.1,2.72,z),(-13.9 if z<18 else -10.9,2.72,z)))
  Bm+=[((-16.7,2.86,-12),(-16.7,2.86,30)),((-14.3,2.86,-12),(-14.3,2.86,18)),((-11.3,2.86,18),(-11.3,2.86,30))]; deckunder(b,r,L,Bm)
  for z in range(-9,30,4):
    for s_ in(-1,1): log(b,(-16.7,1.7,z),(-16.7,2.75,z+s_*1.1),.075,.07,6)
  # 楼梯两边的木扶手
  for z in(26.45,29.55): 
    for u in(0,.5,1): x=-5-6*u; log(b,(x,3*u-.3,z),(x,3*u+1.0,z),.07,.065,7)
    log(b,(-4.9,.93,z),(-11.1,3.93,z),.05,.05,7,seg=3); bar(b,(-5,-.05,z),(-11,2.92,z),.10,.32,s=4,cell=WOOD)
  return b
def deck():
  b=B(); r=rg(22); under(b,-16.95,7.98,-23.95,-12.05); under(b,7.98,18.2,-20.95,-15.05); planks(b,r,-17,8,-24,-12,False,rows=4); planks(b,r,8,18.3,-21,-15,False,rows=2)
  for q in RAILS[4:]: rail(b,r,*q)
  for q in((-17,-12,-17,-24),(-17,-24,8,-24),(8,-24,8,-21)): irail(b,*q)
  L=[(x,z) for x in(-16.6,-11.6,-6.6,-1.6,3.4,7.6) for z in(-12.4,-18,-23.6)]+[(13.6,-15.4),(12.0,-20.6)]; Bm=[((-17,2.86,z),(8,2.86,z)) for z in(-12.3,-15,-18,-21,-23.7)]+[((x,2.7,-12),(x,2.7,-24)) for x in(-16.6,-11.6,-6.6,-1.6,3.4,7.6)]+[((8,2.8,-15.3),(18.2,2.8,-15.3)),((8,2.8,-20.7),(18.2,2.8,-20.7)),((8,2.8,-18),(18.2,2.8,-18))]; deckunder(b,r,L,Bm)
  beam(b,(12.3,3.03,-21.06),(18.5,3.03,-21.06),.24,.20,k=1,ao=.9); beam(b,(17.4,2.962,-14.94),(18.5,2.962,-14.94),.24,.10,k=1,ao=.95)
  beam(b,(18.40,2.955,-21.0),(18.40,2.955,-15.0),.26,.12,k=2,ao=.85)
  # 出口的石门框（正好在穹顶边上）：两根石柱、一道拱、一盏铜灯
  q0,q1=[pol(np.radians(t),R0) for t in(306.6,323.4)]; ry=np.arctan2(-(q1-q0)[2],(q1-q0)[0]); nr=nz(V(-(q1-q0)[2],0,(q1-q0)[0]))
  for q in(q0,q1): boxc(b,q+V(0,4.45,0),(.72,3.7,.72),STN,ry=ry,m=.72); boxc(b,q+V(0,3.12,0),(.92,.34,.92),STN,ry=ry); boxc(b,q+V(0,6.35,0),(.94,.2,.94),STN,ry=ry); None
  e_=nz(q1-q0); mid=(q0+q1)/2; Rr=np.linalg.norm(q1-q0)/2; g_=lambda u,k:mid+e_*(-np.cos(u*np.pi)*(Rr+k))+V(0,6.44+np.sin(u*np.pi)*(1.72+k),0); nr=nz(np.cross(e_,V(0,1,0))); NA=13
  for j in range(NA):
    u,w=j/NA,(j+1)/NA; k_=[1.,.90,1.06][j%3]; o0=.30 if j!=NA//2 else .42; T=.30+[0,.022,.011][j%3]   # 相邻两块错开一点：正面重叠的那条楔形不会互相打架冒出点线
    A_=[g_(u,-.24),g_(w,-.24),g_(w,o0),g_(u,o0)]
    for s_ in(-1,1): P=[p+nr*T*s_ for p in A_]; P=P if (np.cross(P[1]-P[0],P[3]-P[0])@nr)*s_>0 else P[::-1]; quad(b,P,nr*s_,STN,ao=k_)
    for p0,p1,n_ in((A_[3],A_[2],nz((A_[3]+A_[2])/2-mid-V(0,6.0,0))),(A_[0],A_[1],-nz((A_[0]+A_[1])/2-mid-V(0,6.0,0)))): P=[p0+nr*T,p1+nr*T,p1-nr*T,p0-nr*T]; P=P if np.cross(P[1]-P[0],P[3]-P[0])@n_>0 else P[::-1]; quad(b,P,n_,STN,ao=k_*(.62 if n_[1]<0 else 1.))
  return b
def step(): b=B(); r=rg(5); [beam(b,(x,.225,-1.5),(x,.225,1.5),.29,.07,k=k+1,ao=1-.08*k) for k,x in enumerate((-.15,.15))]; bar(b,(-.27,.10,-1.46),(-.27,.10,1.46),.045,.20,s=2,cell=WOOD); bar(b,(.27,.10,-1.46),(.27,.10,1.46),.045,.20,s=2,cell=WOOD); [beam(b,(-.28,.10,z),(.28,.10,z),.09,.17,k=2,ao=.75) for z in(-1.42,0,1.42)]; b.p[:]=[np.asarray(p,float)-V(0,.11,0) for p in b.p]; return b   # 每一级是一只有踢板的木箱阶，坐在地上，不再半截埋进土里
def poly(b,c,rad,r,y,s=None,n=None,sink=.0):
  """一块不规则石板：角磨圆了、边上一圈倒角受光，中间微微凹一点（踩出来的）"""
  id_=r.random(); n=n or int(r.integers(5,8)); a=np.sort((np.arange(n)+r.uniform(-.28,.28,n))*2*np.pi/n+r.random()*6); q=rad*r.uniform(.86,1.10,n); K=np.stack([np.cos(a)*q,np.sin(a)*q],1); E=[]
  for j in range(n):                                                        # 每个角切成三个点，边中间再随机推一下
    p0,p1,p2=K[j-1],K[j],K[(j+1)%n]; t=r.uniform(.24,.38); A_,Z_=p1+(p0-p1)*t,p1+(p2-p1)*t; E+=[A_,(A_+Z_)/2*.42+p1*.58,Z_,(p1+p2)/2*r.uniform(.965,1.03)]
  E=np.array(E); m=len(E); L=np.hypot(E[:,0],E[:,1])[:,None]; d=E/L; k=r.uniform(.84,1.08); w=(STN[2]-STN[0])/2; uc=np.array([(STN[0]+STN[2])/2,(STN[1]+STN[3])/2]); ph=r.random()*6.28; ro=np.array([[np.cos(ph),-np.sin(ph)],[np.sin(ph),np.cos(ph)]]); uv=lambda P:uc+np.clip((P/rad*.60)@ro,-.66,.66)*np.array([w,(STN[3]-STN[1])/2])
  ring3=lambda P,h:np.stack([c[0]+P[:,0],np.full(m,h),c[1]+P[:,1]],1); bv=min(.05,rad*.13); T=E-d*bv; P0=ring3(T,y+.002); P1=ring3(E,y-.016); P2=ring3(E+d*.022,y-.075); up=np.tile([0,1.,0],(m,1)); od=np.stack([d[:,0],0*d[:,0],d[:,1]],1); U_=uv if s is None else (lambda P:np.tile(sw(s),(len(P),1)))
  I=[[0,1+(j+1)%m,1+j] for j in range(m)]; f=lambda o0,o1:[t for j in range(m) for t in ([o0+j,o0+(j+1)%m,o1+j],[o0+(j+1)%m,o1+(j+1)%m,o1+j])]
  b.add(np.vstack([[[c[0],y+.012*min(1,rad/.4),c[1]]],P0,P1,P2]),nz(np.vstack([[[0,1,0]],up+od*.20,up+od*1.25,od+up*.15])),np.vstack([U_(np.zeros((1,2))),U_(T),U_(E),U_(E*1.04)]),np.vstack([np.tile([k*.95,0,id_,0],(m+1,1)),np.tile([k*1.04,0,id_,0],(m,1)),np.tile([.26,0,id_,0],(m,1))]),I+f(1,1+m)+(f(1+m,1+2*m) if rad>.42 or y>.04 else []))
from arch4_paths import PATHS4
def tile(b,P,n,cell,s,ao,c=(0.,31.),R=2.42,m=4):
  """贴着圆形拼花的方砖：伸进圆里的部分沿着圆边切掉"""
  P=[V(*p) for p in P]; U=[(cell[0],cell[3]),(cell[2],cell[3]),(cell[2],cell[1]),(cell[0],cell[1])] if cell is not None else [sw(s)]*4; bl=lambda Q,u,v:(np.array(Q[0])*(1-u)+np.array(Q[1])*u)*(1-v)+(np.array(Q[3])*(1-u)+np.array(Q[2])*u)*v; A=[];T=[]
  for i in range(m+1):
    for j in range(m+1):
      p=bl(P,i/m,j/m); d=V(p[0]-c[0],0,p[2]-c[1]); q=np.hypot(d[0],d[2]); p=p+d/q*(R-q) if q<R else p; A.append(p); T.append(bl(U,i/m,j/m))
  I=[]
  for i in range(m):
    for j in range(m):
      a=i*(m+1)+j; f=[a,a+m+1,a+m+2,a+1]
      if np.linalg.norm(np.cross(A[f[2]]-A[f[0]],A[f[3]]-A[f[1]]))<1e-4: continue
      I+=[[f[0],f[1],f[2]],[f[0],f[2],f[3]]] if np.cross(P[1]-P[0],P[3]-P[0])[1]>0 else [[f[0],f[2],f[1]],[f[0],f[3],f[2]]]
  if I: b.add(np.array(A),n,T,[ao,0,.5,0],I)
def medal(b,x,z,y):
  """门厅正中的马赛克：一圈圈小石片，当中一棵两片叶的小苗（种子温室的徽记）"""
  Q=lambda p,*a:quad(b,p if np.cross(p[1]-p[0],p[3]-p[0])[1]>0 else p[::-1],*a)
  r=rg(808); P=lambda q,a,h=0.:V(x+np.cos(a)*q,y+h,z+np.sin(a)*q)
  disc(b,(x,y-.012,z),(0,1,0),2.08,STONEM,40,.80); disc(b,(x,y+.010,z),(0,1,0),2.42,SOIL,40,.7) if False else None
  for k in range(40): a0,a1=k*2*np.pi/40,(k+1)*2*np.pi/40; Q([P(2.0,a0,.011),P(2.42,a0,.011),P(2.42,a1,.011),P(2.0,a1,.011)],V(0,1,0),None,STONEM,.62,.5,.45)
  for q0,q1,n,C in((1.86,2.04,44,(STONEL,STONEM)),(1.62,1.84,36,(TEALD,VERDD)),(1.46,1.60,34,(CREAM,CLOTHL)),(1.24,1.44,28,(TERRA,TERRAL,BRICK)),(1.12,1.22,30,(CREAM,CLOTHL))):
    for k in range(n):
      a0,a1=(k+.045)*2*np.pi/n,(k+.955)*2*np.pi/n; h=r.normal(0,.0015); Q([P(q0,a0,h),P(q1,a0,h),P(q1,a1,h),P(q0,a1,h)],V(0,1,0),None,C[int(r.integers(len(C)))],r.uniform(.80,1.02),r.random(),.45)
  for q0,q1,n in((.88,1.10,24),(.66,.86,19),(.44,.64,14),(.22,.42,9),(.0,.20,5)):
    for k in range(n): a0,a1=(k+.05)*2*np.pi/n+q0,(k+.95)*2*np.pi/n+q0; Q([P(q0,a0),P(q1,a0),P(q1,a1),P(q0,a1)],V(0,1,0),None,(CLOTHL,CREAM,STONEL)[int(r.integers(3))],r.uniform(.84,1.),r.random(),.45)
  for k in range(30):                                                     # 最外面一圈整石边，把方砖的碎角压住
    a0,a1=(k+.045)*2*np.pi/30,(k+.955)*2*np.pi/30; Q([P(2.05,a0,.019),P(2.39,a0,.019),P(2.39,a1,.019),P(2.05,a1,.019)],V(0,1,0),STN,CREAM,r.uniform(.86,1.04),r.random(),.0)
  for s_ in(-1,1):                                                        # 两片叶子，朝着进门的方向立着
    c=lambda t:V(x+s_*(.04+.80*t),y,z+.12-.62*t+.30*t*t); w=lambda t:.29*np.sin(np.pi*min(1,t*.93+.05))**.8; nn_=lambda t:(lambda d:V(-d[2],0,d[0]))(nz(c(min(1,t+.02))-c(max(0,t-.02))))
    for k in range(12):
      t0,t1=k/12,(k+1)/12; g_=.020; Q([c(t0)-nn_(t0)*(w(t0)+g_)+V(0,.008,0),c(t0)+nn_(t0)*(w(t0)+g_)+V(0,.008,0),c(t1)+nn_(t1)*(w(t1)+g_)+V(0,.008,0),c(t1)-nn_(t1)*(w(t1)+g_)+V(0,.008,0)],V(0,1,0),None,STONEM,.50,.5,.45)
    for k in range(7):
      for e in(-1,1):
        for j in(0,1):
          t0,t1=(k+.05+.18*j)/7.4,(k+.94+.18*j)/7.4; u0,u1=(.05+.49*j),(.49+.49*j); t1=min(t1,.995); Q([c(t0)+nn_(t0)*w(t0)*u0*e+V(0,.013,0),c(t0)+nn_(t0)*w(t0)*u1*e+V(0,.013,0),c(t1)+nn_(t1)*w(t1)*u1*e+V(0,.013,0),c(t1)+nn_(t1)*w(t1)*u0*e+V(0,.013,0)],V(0,1,0),None,(LEAFL if e*s_>0 else LEAFM) if j else (LEAFM if e*s_>0 else MOSS),r.uniform(.80,1.06),r.random(),.45)
  Q([V(x-.075,y+.008,z+1.13),V(x+.075,y+.008,z+1.13),V(x+.075,y+.008,z+.08),V(x-.075,y+.008,z+.08)],V(0,1,0),None,STONEM,.50,.5,.45)
  for k in range(9): z0=z+.10+k*.112; Q([V(x-.05,y+.013,z0+.100),V(x+.05,y+.013,z0+.100),V(x+.05,y+.013,z0),V(x-.05,y+.013,z0)],V(0,1,0),None,MOSS if k%2 else LEAFM,r.uniform(.84,1.),r.random(),.45)
def floor():
  b=B(); r=rg(31)
  for i in range(16):                                                     # 门厅：石砖和陶砖一块隔一块
    for j in range(16):
      x,z=-4.69+i*.625,26.32+j*.62
      r.random()
      if np.hypot(x-.0,z-31.0)<2.0: continue
      s=.292; y=.016+r.normal(0,.004); t=r.normal(0,.006,2); P=[V(x-s,y-t[0]+t[1],z+s),V(x+s,y+t[0]+t[1],z+s),V(x+s,y+t[0]-t[1],z-s),V(x-s,y-t[0]-t[1],z-s)]; k=r.uniform(.82,1.05); rr=int(r.integers(4)); args=(V(0,1,0),STN if (i+j)%2 else None,[TERRA,TERRAL,BRICK][int(r.integers(3))],k*(1 if (i+j)%2 else .92)); tile(b,P[rr:]+P[:rr],*args) if np.hypot(x,z-31.0)<2.85 else quad(b,P[rr:]+P[:rr],*args)
  medal(b,0,31.0,.016)
  def near(p,L,d): return any((np.hypot(p[0]-a,p[1]-c)<d+q) for a,c,q in L)
  L=[(3,-1,1.75),(6.25,14.75,0),(2,8,.0)]
  for q,n,rd in((2.15,14,.42),(3.02,20,.45)):                             # 苗床四周两圈石板
    for k in range(n): a=k*2*np.pi/n+q; c=(3+np.cos(a)*q,-1+np.sin(a)*q); poly(b,c,rd,r,.032,n=5); L.append((*c,rd*.9))
  import lib_terrain as lt; from plan4 import FLOWERS4; cut=lambda p,rd: any(np.hypot(p[0]-a,p[1]-c)-rd<1.12*s_ for a,c,s_ in FLOWERS4)   # 喷嚏花底下不铺石板，不然石头从花瓣里顶出来
  for P,w in PATHS4+[([(0,54.0),(.3,49),(.4,44),(0,40),(0,36.4)],1.35),([(0,40),(2.4,39.4),(4,39)],.95),([(-5,44),(0,43),(6,44)],.9)]:
    q=lt.catmull([(a,c,0) for a,c in P],.12)[:,:2]
    for it in range(int(len(q)*w*9)):                                      # 先铺大块再用小块填缝，连成一条看得清的路
      p=q[r.integers(len(q))]+r.uniform(-1,1,2)*w*.72; rd=(.46 if it<len(q)*w*3 else .30 if it<len(q)*w*6 else .19)*r.uniform(.88,1.08)
      if near(p,L,rd*.90+.02): continue
      poly(B() if cut(p,rd) else b,p,rd,r,.030 if p[1]<30 else .050); L.append((p[0],p[1],rd))   # 随机数照样用掉，别的石板一块都不动
  np.save(os.environ.get('OUT','/home/claude/w4')+'/slabs.npy',np.array(L[3:],float)); np.save(os.environ.get('OUT','/home/claude/w4')+'/slabs_cut.npy',np.array([bool(cut(q,q[2])) for q in L[3:]]))   # 第二个：哪几块没有真的铺
  planks(b,r,14.2,24,-4,8,True,y=.022,rows=3)                             # 种子库：木地板
  return b
