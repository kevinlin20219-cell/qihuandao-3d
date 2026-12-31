"""第四章支线的道具：六颗种子、种子图书馆、拉杆和小铁门、瞭望台、喷水壶、六处要浇水的植物、滑藤。造型函数在 models4.py，这里只有新的；models4.py 打包时一起收进去。
原点和 src/level/ch4_side.ts 里各个组的原点一致（见每个函数的说明）。"""
import numpy as np
from models4 import *
def oring(b,c,R,r,n,e1,e2,m=12,k=5,s=BRASS):
  """随便哪个朝向的圆环：c 圆心、R 半径、r 粗细；圆在 e1、e2 两个方向张开的平面里（n 只是写给人看的法线）"""
  a=np.linspace(0,2*np.pi,m+1); u,v=sw(s); tube(b,V(*c)+np.cos(a)[:,None]*nz(V(*e1))*R+np.sin(a)[:,None]*nz(V(*e2))*R,np.full(m+1,r),k,(u,v,u,v))
# ---------------------------------------------------------------- 六颗种子（原点在正中，半径约 0.2，比真的大很多，孩子远远就能认出来）
def sdan():
  """蒲公英：一根细柄，下面挂着种子，上面一把小白伞"""
  b=B(); lathe(b,[(.0,-.26),(.030,-.22),(.040,-.17),(.022,-.10),(.008,-.07)],8,BRASSD); rod(b,(0,-.08,0),(0,.07,0),.009,CLOTH,5); blob(b,(0,.07,0),(.022,.018,.022),WHITE,1,8,6)
  for k in range(22):
    a=k*2.399; e=.12+.9*(k/22); d=V(np.cos(a)*np.cos(e),np.sin(e)*.9,np.sin(a)*np.cos(e)); p=V(0,.07,0)+d*.20; rod(b,(0,.07,0),p,.0045,WHITE,3,caps=False)
    for q in range(5): t=q*1.257; u=nz(np.cross(d,[.2,1,.3])); w=np.cross(d,u); z=p+(u*np.cos(t)+w*np.sin(t))*.034+d*.014; b.add([p-u*.004,p+u*.004,z],d,np.tile(sw(WHITE),(3,1)),[1,0,.5,0],[[0,1,2],[0,2,1]])
  return b
def smap():
  """枫树：两颗小坚果，各带一片往下撇的翅膀"""
  b=B()
  for s in(-1,1):
    blob(b,(s*.045,.05,0),(.050,.045,.036),BRASSD,1,12,8); P=[];U=[];C=[]; n=9
    for i in range(n+1):
      t=i/n; c=V(s*(.07+.21*t),.06-.15*t*t,.0); w=.030+.075*np.sin(np.pi*min(1,t*1.02)**.8); 
      for q,dy in((0,.35),(1,-1.)): P.append(c+V(s*.02*q*t,dy*w,.012*np.sin(t*9)*q)); U.append(sw(ORG if q else CLOTH)); C.append([1.-.12*(1-q),0,.5,0])
    I=[[2*i,2*i+2,2*i+1] for i in range(n)]+[[2*i+1,2*i+2,2*i+3] for i in range(n)]; b.add(P,(0,0,1),U,C,I); b.add(np.array(P)-V(0,0,.004),(0,0,-1),U,C,[[a,c,d] for a,d,c in I])
    for i in range(6): t=.15+i*.14; c=V(s*(.07+.21*t),.06-.15*t*t,.006); rod(b,c+V(0,.02,0),c+V(s*.05,-.062-.02*np.sin(t*3),.0),.0035,BRASSD,3,caps=False)
  rod(b,(0,.06,0),(0,.20,0),.010,MOSS,5); return b
def scoc():
  """椰子：棕色的壳、一丝丝的毛、三个小圆点"""
  b=B(); r=rg(5); blob(b,(0,0,0),(.21,.185,.19),2,.95,24,16,ao0=.55)
  for k in range(90): a=r.random()*6.28; e=r.uniform(-1.3,1.3); d=V(np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)); p=d*V(.212,.187,.192); t=nz(np.cross(d,[0,0,1])*r.choice([-1,1])+V(.9,r.normal(0,.3),0)); w=nz(np.cross(d,t))*.006; b.add([p-w,p+w,p+t*r.uniform(.05,.11)+d*r.uniform(-.004,.014)],d,np.tile(sw([CLOTH,BRASSD,2][k%3]),(3,1)),[r.uniform(.7,1.),0,.5,0],[[0,1,2],[0,2,1]])
  for x,y in((-.055,.035),(.055,.035),(0,-.045)): blob(b,(x,y,.180),(.024,.026,.018),DARK,1,10,6)
  return b
def sbur():
  """苍耳：熟透的褐色小刺球，刺短一点，每根刺尖上有个弯钩"""
  b=B(); blob(b,(0,0,0),(.118,.160,.118),BRASSD,1,18,12,ao0=.7)
  for k in range(64):
    y=1-2*(k+.5)/64; a=k*2.399; q=np.sqrt(1-y*y); d=V(np.cos(a)*q,y,np.sin(a)*q); p=d*V(.112,.150,.112); L=.058; rod(b,p,p+d*L,.0090,CLOTH if k%3 else CLOTHL,4,r1=.004,caps=False); e=p+d*L; h=nz(V(0,1,0)-d*d[1]+V(.01,0,0)); rod(b,e,e+h*.026-d*.012,.005,BRASSD,3,r1=.002,caps=False)
  return b
def sche():
  """樱桃：两颗红果子，两根细柄连在一片叶子下面"""
  b=B()
  for x,y,c in((-.085,-.09,RED),(.09,-.13,PDEEP)):
    blob(b,(x,y,0),(.088,.082,.088),c,1,18,12,ao0=.7); blob(b,(x-.03,y+.045,.055),(.016,.012,.010),WHITE,1,8,5); pipe(b,smooth([[x,y+.07,0],[x*.7,y+.18,.01],[.01,.17,0]],4),.008,LEAFM,5)
  strip(b,V(.01,.17,0),V(1,0,.25),.20,.11,BAN,up=.35,droop=.9,seg=3,ao=(.8,1.),wind=.0,fold=.2); rod(b,(-.01,.165,0),(.035,.185,0),.014,2,6); return b
def sbal():
  """凤仙花的果子：鼓鼓的，有五条棱，顶上裂开一点，露出里面的小圆种子"""
  b=B(); m=30; prof=[(-.20,.012),(-.15,.055),(-.06,.115),(.03,.128),(.11,.092),(.17,.040),(.20,.008)]; P=[];N_=[];C=[];I=[]; U=[]
  for y,q in prof:
    for j in range(m+1): a=j/m*2*np.pi; k=1-.16*abs(np.cos(a*2.5)); P.append(V(np.cos(a)*q*k,y,np.sin(a)*q*k)); N_.append(V(np.cos(a),y*1.6,np.sin(a))); C.append([.62+.38*(k-.84)/.16,0,.5,0]); U.append(sw(LEAFL if k>.92 else LEAFM))
  [I.extend([[i*(m+1)+j,(i+1)*(m+1)+j,i*(m+1)+j+1],[i*(m+1)+j+1,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1]]) for i in range(len(prof)-1) for j in range(m)]; b.add(P,nz(np.array(N_)),U,C,I)
  pipe(b,smooth([[0,.19,0],[.01,.25,0],[.05,.29,0]],4),.010,LEAFM,5); b.add([[-.022,-.09,.122],[.022,-.09,.122],[.030,.02,.130],[-.030,.02,.130],[0,.10,.105]],(0,0,1),np.tile(sw(DARK),(5,1)),[1,0,.5,0],[[0,1,2],[0,2,3],[3,2,4]]); [blob(b,(x,y,.126),(.018,.018,.014),BRICK,1,8,5) for x,y in((0,-.06),(-.010,-.018),(.012,.022),(0,.058))]; return b
SEEDS4=[sdan,smap,scoc,sbur,sche,sbal]
# ---------------------------------------------------------------- 种子图书馆：靠东墙的小木架，面朝 -x；原点在架子正中的地面。罐子的玻璃在 ch4_art.ts 里画
def lib4():
  b=B(); r=rg(41); D=.50; W=2.0
  for z in(-1,1): boxc(b,(0,.80,z*(W/2-.04)),(D,1.60,.08),WOOD,m=1.1); [bar(b,(x,-.02,z*(W/2-.04)),(x,1.64,z*(W/2-.04)),.075,s=VERD) for x in(-D/2,D/2)]; [blob(b,(x,1.70,z*(W/2-.04)),(.050,.060,.050),BRASS,1,10,7) for x in(-D/2,)]
  boxc(b,(D/2-.03,.80,0),(.05,1.50,W-.1),WOOD,m=1.0,ao=.52)
  for y in(.52,1.04,1.56): beam(b,(0,y,-W/2+.05),(0,y,W/2-.05),D-.04,.05,k=int(y*4),ao=.95); bar(b,(-D/2+.01,y+.035,-W/2+.08),(-D/2+.01,y+.035,W/2-.08),.022,.045,s=CREAM)
  for i in range(2):                                                       # 下面两个抽屉
    z=-.47+i*.94; bar(b,(-.19,.27,z-.43),(-.19,.27,z+.43),.10,.40,s=[TEALL,VERD][i]); oring(b,V(-.262,.27,z),.048,.012,V(1,0,0),V(0,1,0),V(0,0,1),14,5,BRASS); quad(b,[V(-.245,.35,z-.13),V(-.245,.35,z+.13),V(-.245,.43,z+.13),V(-.245,.43,z-.13)],V(-1,0,0),None,WHITE)
  for k in range(6):                                                       # 六块小名牌，六种颜色
    z=-.62+(k%3)*.62; y=1.02 if k<3 else .50; bar(b,(-D/2-.012,y+.0,z-.13),(-D/2-.012,y+.0,z+.13),.018,.10,s=WHITE); blob(b,(-D/2-.024,y,z),(.008,.032,.032),[YEL,ORG,2,LEAFM,RED,LEAFL][k],1,10,6)
  for s in(-1,1):                                                          # 小屋顶：两坡木瓦
    for q in range(4): t0=q/4; z0=s*(1.18-1.18*t0); y0=1.62+.40*t0; bar(b,(-.40,y0+.02,z0-s*.17),(.32,y0+.02,z0-s*.17),.35,.035,s=[TERRA,TERRAL,BRICK,TERRAL][q],up=nz(V(0,1.18,s*.40)))
  bar(b,(-.42,2.05,0),(.34,2.05,0),.10,.07,s=CREAM); b.add([[-.36,1.60,-.92],[-.36,1.60,.92],[-.36,1.94,0]],(-1,0,0),np.tile(sw(CREAM),(3,1)),[.95,0,.5,0],[[0,1,2],[0,2,1]])
  blob(b,(-.385,1.72,0),(.02,.085,.060),BRASSD,1,12,8); [strip(b,V(-.40,1.78,0),V(-.02,0,s),.17,.09,BAN,up=.9,droop=.7,seg=3,ao=(.9,1.),wind=.0) for s in(-1,1)]
  return b
def jarl():
  """罐子的木塞、铜圈和垫在里面的一层白沙；原点在罐子正中（高 0.32）"""
  b=B(); lathe(b,[(.085,.150),(.092,.158),(.092,.205),(.080,.215),(0,.215)],14,2); lathe(b,[(.088,.128),(.098,.135),(.088,.146)],14,BRASS); lathe(b,[(.0,-.158),(.118,-.158),(.120,-.125),(0,-.118)],14,CLOTHL); return b
# ---------------------------------------------------------------- 拉杆（上层）、小铁门（下层墙上）
def lev4():
  """拉杆座：原点在栈桥面上；铁链从地板缝里通到下面"""
  b=B(); boxc(b,(0,.06,0),(.46,.12,.40),WOOD,m=.8); [bar(b,(z*0+.0,.10,z*.10),(.0,.80,z*.10),.17,.05,s=VERDD,up=(0,0,1)) for z in(-1,1)]; rod(b,(0,.75,-.16),(0,.75,.16),.055,BRASS,12); rivets(b,[(x,.125,z) for x in(-.18,.18) for z in(-.15,.15)],(0,1,0)); a=np.linspace(-.2,1.2,9); u,v=sw(BRASSD); tube(b,[[-np.sin(q)*.30,.75-.0+np.cos(q)*.30-.0,.12] for q in a],np.full(9,.013),5,(u,v,u,v))
  for k in range(9): oring(b,V(.13,.62-.09*k,0),.036,.010,V(0,1,0) if k%2 else V(0,0,1),V(1,0,0),V(0,0,1) if k%2 else V(0,1,0),10,4,STEEL)
  return b
def lbar4():
  """拉杆：原点在转轴上，往上 0.85 米"""
  b=B(); rod(b,(0,-.05,0),(0,.78,0),.030,STEEL,9,r1=.024); lathe(b,[(.030,.50),(.044,.52),(.044,.74),(.030,.76)],10,2); blob(b,(0,.84,0),(.082,.082,.082),RED,1,16,10); return b
def nook4():
  """小铁门的石框，面朝 +x；原点在 NOOK 的地面，门板 0.9 宽、1.1 高，离地 0.2"""
  b=B(); boxc(b,(-.10,.10,0),(.42,.22,1.36),STN,m=.7); [boxc(b,(-.10,.78,z*.58),(.38,1.18,.24),STN,m=.7) for z in(-1,1)]; boxc(b,(-.10,1.44,0),(.46,.22,1.50),STN,m=.75); boxc(b,(-.10,1.44,0),(.52,.30,.26),STN,m=.5)
  quad(b,[V(-.20,.18,.48),V(-.20,.18,-.48),V(-.20,1.36,-.48),V(-.20,1.36,.48)],V(1,0,0),BRK,ao=.62)   # 门洞里面是暗一点的砖，不是一块黑
  for k in range(7): oring(b,V(.10,1.62+.09*k,-.52),.036,.010,V(0,1,0) if k%2 else V(0,0,1),V(1,0,0),V(0,0,1) if k%2 else V(0,1,0),10,4,STEEL)
  for z in(-.34,.0,.36): strip(b,V(.06,1.52,z),V(.6,0,z*.6),.42,.16,BAN,up=.5,droop=1.6,seg=4,ao=(.6,1.),wind=.2)
  return b
def idoor4():
  """铁门板：原点在合页（门的一边、下沿），往 +z 0.9 米、往上 1.1 米"""
  b=B(); bar(b,(0,.55,.03),(0,.55,.87),.045,1.08,s=VERDD)
  for z in(.06,.84): bar(b,(.03,.03,z),(.03,1.07,z),.03,.07,s=STEELD,up=(0,0,1))
  for y in(.10,.36,1.00): bar(b,(.03,y,.03),(.03,y,.87),.03,.075,s=STEELD)
  rivets(b,[(.045,y,z) for y in(.10,.36,1.00) for z in(.06,.32,.58,.84)],(1,0,0),.026); disc(b,(.026,.70,.45),(1,0,0),.17,DARK,20,.6); oring(b,V(.04,.70,.45),.18,.026,V(1,0,0),V(0,1,0),V(0,0,1),22,6,BRASS); [rod(b,(.035,.70-.16,.45+k*.085),(.035,.70+.16,.45+k*.085),.012,STEEL,6,caps=False) for k in(-1,0,1)]
  oring(b,V(.06,.55,.76),.050,.013,V(0,0,1),V(0,1,0),V(1,0,0),14,5,BRASS); return b
# ---------------------------------------------------------------- 穹顶瞭望台：原点在平台面正中；四根粗绳吊在穹顶铁架上
def nest4():
  b=B(); n=9; W=2.8
  for k in range(n): z=-W/2+(k+.5)*W/n; beam(b,(-W/2,-.05,z),(W/2,-.05,z),W/n-.014,.07,k=k,ao=.9+.1*(k%3==0))
  for s in(-1,1): beam(b,(s*1.0,-.16,-W/2),(s*1.0,-.16,W/2),.16,.16,k=1); beam(b,(-W/2,-.29,s*.85),(W/2,-.29,s*.85),.14,.12,k=2)
  C=[(x*1.32,z*1.32) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))]
  for i,(x,z) in enumerate(C):
    log(b,(x,-.34,z),(x,1.02,z),.062,.056,8); blob(b,(x,1.07,z),(.078,.065,.078),BRASS,1,10,7); rope(b,V(x,.98,z),V(x*.55,3.55,z*.55),0,.026); ring(b,V(x,.92,z),.068,.022,m=12,sw_=4); x2,z2=C[(i+1)%4]; mids=[(x*(1-t)+x2*t,z*(1-t)+z2*t) for t in(1/3,2/3)]
    if i==2:                                                              # 南边正中间开一个口，给滑藤用：两根柱子接高（横杆和藤在 nvine4 里），绳子只拉到柱子
      for s_ in(-1,1):
        mx=s_*VGW; log(b,(mx,-.02,z),(mx,VG_N+.10,z),.052,.046,8); blob(b,(mx,VG_N+.15,z),(.066,.055,.066),BRASS,1,10,7); [rope(b,V(s_*1.32,y,z),V(mx,y,z),.03,.020) for y in(.46,.86)]
      continue
    for y in(.46,.86): rope(b,V(x,y,z),V(x2,y,z2),.05,.020)
    for mx,mz in mids: log(b,(mx,-.02,mz),(mx,.88,mz),.034,.030,6)
  # 望远镜：三脚架、铜镜筒
  o=V(-.72,0,-.70); [log(b,o+V(np.cos(a)*.34,0,np.sin(a)*.34),o+V(0,.98,0),.022,.020,6) for a in(.4,2.5,4.6)]; rod(b,o+V(0,.96,0),o+V(0,1.06,0),.05,BRASSD,10); d=nz(V(-.75,.12,-.65)); c=o+V(0,1.13,0); rod(b,c-d*.42,c+d*.10,.052,BRASS,14); rod(b,c+d*.08,c+d*.52,.070,2,14); rod(b,c+d*.50,c+d*.58,.080,BRASS,14); rod(b,c-d*.48,c-d*.40,.060,DARK,12)
  # 小旗、挂着的提灯、一只坐垫
  log(b,(1.32,1.0,-1.32),(1.32,2.05,-1.32),.026,.018,6); P=[V(1.34,2.0,-1.32),V(1.34,1.55,-1.32),V(1.95,1.72,-1.22)]; [b.add(P,n_,np.tile(sw(YEL),(3,1)),[1,.3,.5,0],I) for n_,I in((V(0,0,1),[[0,1,2]]),(V(0,0,-1),[[0,2,1]]))]; blob(b,(1.52,1.77,-1.285),(.055,.055,.012),RED,1,10,6); lantern(b,V(1.20,.52,1.24),.9); blob(b,(.75,.07,-.75),(.30,.075,.30),PINK,.55,16,8); blob(b,(.70,.19,-.80),(.24,.065,.24),TEALL,.55,16,8)
  for k in range(10): x,z=C[k%4]; x2,z2=C[(k+1)%4]; t=(k*.37)%1; strand(b,V(x*(1-t)+x2*t,.86,z*(1-t)+z2*t),V(0,0,1),.45+.35*(k%3),k%8,.5,-.08,1.2)
  return b
# ---------------------------------------------------------------- 喷水壶：原点在壶身正中，壶嘴朝 +x
def wcan4():
  b=B(); o=V(0,-.17,0); lathe(b,[(.165,0),(.175,.02),(.170,.24),(.130,.30),(.105,.31)],18,BRASS,o=o); lathe(b,[(.178,.05),(.184,.07),(.178,.09)],18,RED,o=o); lathe(b,[(.174,.20),(.180,.215),(.173,.23)],18,TEALD,o=o); disc(b,o+V(0,.305,0),(0,1,0),.105,WATER_,16,.85)
  pipe(b,smooth([o+V(.15,.08,0),o+V(.27,.17,0),o+V(.36,.33,0)]),.026,BRASSD,9); rod(b,o+V(.352,.315,0),o+V(.40,.39,0),.030,BRASS,12,r1=.075); disc(b,o+V(.404,.396,0),nz(V(.55,.85,0)),.070,STEELD,14); lathe(b,[(.030,0),(.046,.012),(.046,.034),(.030,.046)],12,RED,o=o+V(.325,.265,0))
  a=np.linspace(-1.1,1.9,11); u,v=sw(TEAL); tube(b,np.stack([-.09-np.cos(a)*.17,.17+np.sin(a)*.17-.05,0*a],1),np.full(11,.018),6,(u,v,u,v)); a=np.linspace(.25,2.9,9); tube(b,np.stack([np.cos(a)*.10,.13+np.sin(a)*.11,0*a],1),np.full(9,.014),6,(u,v,u,v)); return b
# ---------------------------------------------------------------- 六处要浇水的植物：盆（一直在）+ 蔫的 / 开花的（二选一），原点都和盆底一致；高花篮原点在篮子中心
def wtray4():
  b=B(); [boxc(b,(s*.33,.17,0),(.06,.34,.72),WOOD,m=.8) for s in(-1,1)]; [boxc(b,(0,.17,s*.33),(.72,.34,.06),WOOD,m=.8) for s in(-1,1)]; [bar(b,(x*.345,-.01,z*.345),(x*.345,.40,z*.345),.06,s=VERD) for x in(-1,1) for z in(-1,1)]; quad(b,[V(-.31,.30,.31),V(.31,.30,.31),V(.31,.30,-.31),V(-.31,.30,-.31)],V(0,1,0),None,SOIL,.85); bar(b,(.39,.30,-.20),(.39,.62,-.20),.03,s=2); bar(b,(.40,.66,-.30),(.40,.66,-.10),.03,.14,s=WHITE); blob(b,(.418,.66,-.20),(.008,.04,.03),WATER_,1,8,6); return b
def wdry0():
  b=B(); r=rg(51)
  for k in range(9): x,z=-.21+(k%3)*.21,-.21+(k//3)*.21; a=r.random()*6.28; d=dirv(a); P=smooth([[x,.29,z],V(x,.40,z)+d*.02,V(x,.41,z)+d*.09,V(x,.33,z)+d*.13],3); pipe(b,P,.009,CLOTH,4); [strip(b,P[-1],dirv(a+q),.10,.06,BAN,up=-.2,droop=1.6,seg=2,ao=(.55,.7),wind=.02) for q in(-.7,.7)]
  return b
def wok0():
  b=B(); r=rg(52)
  for k in range(9):
    x,z=-.21+(k%3)*.21+r.normal(0,.015),-.21+(k//3)*.21+r.normal(0,.015); h=r.uniform(.20,.32); pipe(b,[[x,.29,z],[x,.30+h,z]],.010,LEAFL,4)
    for q in range(5): strip(b,V(x,.33+h*q/5,z),dirv(q*2.4+k),.17-.015*q,.09,BAN,up=.7,droop=.9,seg=2,ao=(.8,1.),wind=.12,rnd=r.random())
    if k%2==0: hibi(b,V(x,.33+h,z),V(r.normal(0,.3),1,.35),.17,(k//2)%3,r.random())
  return b
def wpot4(): b=B(); terra(b,.36,.46); lathe(b,[(.362,.30),(.372,.32),(.366,.34)],14,CREAM); bar(b,(.34,.40,.02),(.34,.70,.02),.03,s=2); bar(b,(.35,.74,-.08),(.35,.74,.12),.03,.14,s=WHITE); blob(b,(.368,.74,.02),(.008,.05,.05),WATER_,1,8,6); return b
def wdry1():
  b=B(); r=rg(53)
  for k in range(9): a=k*.7+r.uniform(-.2,.2); d=dirv(a); P=smooth([d*.05+V(0,.40,0),d*.10+V(0,.80-.02*k,0),d*.26+V(0,.80-.02*k,0),d*.36+V(0,.50,0)],3); pipe(b,P,.012,CLOTH,4); [strip(b,p,dirv(a+q),.20,.09,BAN,up=-.3,droop=1.7,seg=2,ao=(.5,.68),wind=.02) for p,q in((P[-1],.4),(P[-3],-.8),(P[-5],1.))]
  return b
def wok1():
  b=B(); merge(b,hibis(54,1,.70),1.,(0,.42,0)); r=rg(55); [hibi(b,V(np.cos(k*.9)*.50,.70+.28*(k%3),np.sin(k*.9)*.50),nz(V(np.cos(k*.9),.5,np.sin(k*.9))),.30,[1,2,0][k%3],r.random()) for k in range(7)]; return b
def whook4(H=3.5):
  """高花篮的铁钩：原点在地面、篮子正下方；立杆在旁边 0.62 米"""
  b=B(); boxc(b,(.62,.06,0),(.42,.14,.42),STN,m=.6); pipe(b,smooth([[.62,.05,0],[.62,H*.6,0],[.62,H+1.0,0],[.50,H+1.32,0],[.24,H+1.40,0],[.02,H+1.24,0],[0,H+1.05,0]],5),.036,VERDD,8); pipe(b,smooth([[.62,H+.35,0],[.44,H+.62,0],[.34,H+.98,0],[.42,H+1.30,0]],4),.018,BRASS,6); [ring(b,V(.62,y,0),.046,.020,m=12,sw_=BRASS) for y in(.35,1.2,H*.62)]
  o=V(0,H,0); lathe(b,[(.06,-.30),(.26,-.22),(.37,-.02),(.39,.02)],16,CLOTH,ao=.85,o=o); lathe(b,[(.37,.0),(.42,.04),(.37,.08)],16,2,o=o); [rope(b,o+dirv(a)*.37+V(0,.05,0),o+V(0,1.02,0),0,.011) for a in(0,2.09,4.18)]; disc(b,o+V(0,.02,0),(0,1,0),.36,SOIL,16,.8)
  strip(b,V(.62,.12,.0),V(.4,0,.6),.5,.12,BAN,up=1.1,droop=1.0,seg=3,ao=(.6,1.),wind=.15); return b
def wdry2():
  b=B(); r=rg(56)
  for k in range(12): a=k*.52+r.uniform(-.1,.1); d=dirv(a); P=smooth([d*.22+V(0,.02,0),d*.40+V(0,.12,0),d*.47+V(0,-.20,0),d*.45+V(0,-.45-.2*(k%3),0)],3); pipe(b,P,.010,CLOTH,4); [strip(b,p,dirv(a+q),.16,.08,BAN,up=-.4,droop=1.7,seg=2,ao=(.5,.68),wind=.03) for p,q in((P[-1],.3),(P[-4],-.9))]
  return b
def wok2():
  b=B(); r=rg(57)
  for k in range(10): a=k*.63; card(b,dirv(a)*.24+V(0,.16,0),nz(dirv(a)+V(0,.8,0)),[0,1,.01],.62,.62,(FB if k%2 else BU)[0],nz(dirv(a)+V(0,1,0)),[.98,.2,r.random(),1],.08)
  for k in range(16): a=k*.39+r.uniform(-.1,.1); d=dirv(a); strand(b,d*.38+V(0,.08,0),V(-d[2],0,d[0]),r.uniform(.5,1.5),int(r.integers(8)),r.random(),-.12,1.5)
  for k in range(17): a=k*.75+.3; hibi(b,dirv(a)*(.46 if k%2 else .30)+V(0,.12+.20*((k+1)%2)-.18*(k%3==0),0),nz(dirv(a)+V(0,.35,0)),.30,[0,2,1][k%3],r.random())
  return b
# ---------------------------------------------------------------- 滑藤：直接用第四章局部坐标。人是双手抓着藤、挂在下面滑的，所以藤要从玻璃隔断（顶上 2.82 米）上面跨过去
# 两根藤的两头和垂度，src/level/ch4_vine.ts 照抄这几个数（人顺着同一条线滑），要改两边一起改；改完跑 python3 tools/envart/ch4/vine4.py（只换这三个模型）
VINE_G=((-9.20,5.55,-12.12),(-8.85,1.42,-3.30),.10)                      # 北平台 → 花圃
VINE_N=((5.60,10.55,-19.08),(2.30,4.30,-12.42),.14)                      # 瞭望台 → 北平台
VGW,VG_N=.46,1.95                                                         # 瞭望台门架：半宽、横杆离台面多高
def vline(A,Z,sag):
  """从 A 拉到 Z，中间往下坠 sag"""
  A,Z=V(*A),V(*Z); n=int(np.linalg.norm(Z-A)/.22); return [A+(Z-A)*t-V(0,sag*4*t*(1-t),0) for t in np.linspace(0,1,n+1)]
def vrun(b,A,Z,sag,r):
  """一整根藤：主藤加两股缠着的细藤，隔一段长几片垂着的叶子、一朵小花；上头在横杆上绕几圈，下头绑在木桩上"""
  P=vline(A,Z,sag); n=len(P); d=nz(P[-1]-P[0]); side=nz(V(-d[2],0,d[0])); up=np.cross(side,d); up=up if up[1]>0 else -up; u,v=sw(14); tube(b,P,np.linspace(.082,.066,n),9,(*sw(MOSS),*sw(MOSS)))
  for off in(0,np.pi): pipe(b,[p+side*np.cos(i*.85+off)*.080+up*np.sin(i*.85+off)*.080 for i,p in enumerate(P)],.026,MOSS,5)
  for i in range(2,n-1,3): a=np.arctan2(side[2],side[0]); [strip(b,P[i]-up*.03,dirv(a+(0 if q else np.pi)+r.normal(0,.5)),r.uniform(.20,.30),.115,BAN,up=.30,droop=1.7,seg=3,ao=(.7,1.),wind=.2,rnd=r.random()) for q in range(2) if r.random()<.8]
  for i in range(5,n-2,9): s_=1 if (i//9)%2 else -1; hibi(b,P[i]+side*s_*.09+up*.05,nz(side*s_+V(0,.6,0)),.19,(i//9)%3,r.random())
  # 木桩：藤头绕两圈，桩脚长几片叶子
  y0=Z[1]-1.46 if Z[1]<3 else 3.; e=nz(V(d[0],0,d[2]))*.02; log(b,(Z[0]+e[0],y0,Z[2]+e[2]),(Z[0]+e[0],Z[1]+.16,Z[2]+e[2]),.105,.085,9); blob(b,(Z[0]+e[0],Z[1]+.20,Z[2]+e[2]),(.105,.060,.105),BRASS,1,10,7)
  for k in range(3): oring(b,V(Z[0]+e[0],Z[1]-.05+k*.055,Z[2]+e[2]),.112,.030,V(0,1,0),V(1,0,0),V(0,0,1),14,6,MOSS)
  strand(b,V(Z[0]+e[0]+.08,Z[1]-.03,Z[2]+e[2]+.07),V(1,0,.4),.62,3,.5,-.10,1.1)
def vsign(b,x,y,z,yb):
  """指路的小木牌：两根短绳挂在横杆下面，箭头往下（两面都看得见）"""
  [rope(b,(x+dx,y,z),(x+dx,yb+.12,z),0,.010) for dx in(-.10,.10)]; beam(b,(x-.16,yb,z),(x+.16,yb,z),.035,.26,k=2)
  for s in(-1,1): q=z+s*.024; I=[[0,1,2],[3,4,5],[3,5,6]] if s>0 else [[0,2,1],[3,5,4],[3,6,5]]; b.add([[x-.085,yb-.01,q],[x,yb-.09,q],[x+.085,yb-.01,q],[x-.030,yb-.01,q],[x+.030,yb-.01,q],[x+.030,yb+.09,q],[x-.030,yb+.09,q]],(0,0,s),np.tile(sw(YEL),(7,1)),[1,0,.5,0],I)
def vknot(b,A,w):
  """横杆，和绕在上面的藤"""
  X,Y,Z=A; log(b,(X-w-.12,Y,Z),(X+w+.12,Y,Z),.056,.052,7); [oring(b,V(X+dx,Y,Z),.080,.030,V(1,0,0),V(0,1,0),V(0,0,1),12,6,MOSS) for dx in(-.11,-.04,.04,.11)]
def svine4():
  """北平台：栏杆缺口上的木门架、藤、花圃里的木桩"""
  b=B(); r=rg(58); A,Z,sag=VINE_G; X,Y,z=A
  for s in(-1,1): log(b,(X+s*.55,2.9,z),(X+s*.55,Y+.14,z),.080,.068,8); blob(b,(X+s*.55,Y+.20,z),(.095,.075,.095),BRASS,1,10,7); bar(b,(X+s*.55,Y-.42,z),(X+s*.22,Y-.04,z),.05,s=2)
  vknot(b,A,.55); vsign(b,X-.30,Y,z,Y-.52); vrun(b,A,Z,sag,r); return b
def nvine4():
  """瞭望台：横杆、藤、平台边上的木桩（两根柱子在 nest4 里）"""
  b=B(); r=rg(59); A,Z,sag=VINE_N; vknot(b,A,VGW); vsign(b,A[0]-.24,A[1],A[2],A[1]-.42); vrun(b,A,Z,sag,r); return b
def sign4():
  """出口外的路牌：一块牌指着林子，上面刻着一只风铃（下一章的地方）；一块指回温室，刻着小苗"""
  b=B(); log(b,(0,-.4,0),(.03,2.25,0),.080,.066,9); lathe(b,[(.12,2.22),(.09,2.30),(.03,2.42),(0,2.46)],12,TERRA)
  def board(y,d,L,k,icon):
    d=nz(V(*d)); n=nz(np.cross(d,V(0,1,0))); o=V(.02,y,0)+n*.085; beam(b,o-d*.22,o+d*L,.045,.36,k=k); e=o+d*L
    for s in(-1,1): q=n*s*.0225; I=[[0,1,2],[2,1,0]]; b.add([e+q-V(0,.18,0),e+q+V(0,.18,0),e+q+d*.24],n*s,np.tile(sw(2),(3,1)),[1.1,0,.5,0],I)
    for s in(-1,1):
      c=o+d*(L*.42)+n*s*.034; bar(b,c-d*.24-V(0,.0,0)+n*s*.002,c+d*.24+n*s*.002,.012,.27,s=CREAM)
      z=c+n*s*.016
      if icon=='bell':
        P=[(-.11,-.07),(-.085,.0),(-.07,.05),(-.035,.09),(0,.10),(.035,.09),(.07,.05),(.085,.0),(.11,-.07)]; b.add([z]+[z+d*x+V(0,y_+.01,0) for x,y_ in P],n*s,np.tile(sw(BRASS),(10,1)),[1,0,.5,0],[t for k_ in range(8) for t in([0,1+k_,2+k_],[0,2+k_,1+k_])]); blob(b,z-V(0,.075,0),(.020,.020,.014),RED,1,8,5); bar(b,z-V(0,.115,0)-d*.03,z-V(0,.115,0)+d*.03,.008,.05,s=TEAL)
      else: leaf3(b,z-V(0,.04,0),d*.8+V(0,.6,0),.13,.09,LEAFM,LEAFL,n*s); leaf3(b,z-V(0,.04,0),-d*.8+V(0,.6,0),.13,.09,LEAFL,LEAFM,n*s); bar(b,z-V(0,.10,0),z+V(0,.0,0),.014,s=LEAFM)
  board(1.86,(.95,0,-.32),.92,1,'bell'); board(1.40,(-.95,0,.10),.72,2,'sprout')
  for k in range(3): strip(b,V(0,.05,0),dirv(k*2.1+.4),.42,.12,BAN,up=1.2,droop=1.1,seg=3,ao=(.6,1.),wind=.15)
  return b
def all_():
  M={f.__name__:f() for f in(*SEEDS4,lib4,jarl,sign4,lev4,lbar4,nook4,idoor4,nest4,wcan4,wtray4,wdry0,wok0,wpot4,wdry1,wok1,wdry2,wok2,svine4,nvine4)}; M['whook4']=whook4(3.5); M['whook4b']=whook4(3.4); return M
