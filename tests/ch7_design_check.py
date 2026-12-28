"""第七章设计稿核对：坐标不重叠、东西都站得下、三道题都有解。python3 tests/ch7_design_check.py [俯视图.png]"""
import sys, itertools, math
PIT=(0,62); PIT_R=6.0; GROUND=(-18,18,42,84); RING_R=9.2; RING_OFF=22.5   # 地面：圆坑、八片叶子石座（错开半格，正前方和水渠口留空）
TREE=(0,-30); DECK_R=11.0; TRUNK_R=3.2                       # 天上：大树下的平台
ISLES=dict(glass=(-20,-12),wheel=(-20,-48),cherry=(20,-12),gear=(20,-48)); ISLE_R=7.5
NAMES=dict(glass='小温室',wheel='雪地水车',cherry='樱花石琴',gear='齿轮小门')
WHO=dict(glass='佑佑 欧弟',wheel='汤团 甲寻',cherry='派派 北北',gear='甲溯 涵涵')
# (名字, x, z, 占地半径)
OBJ=dict(
 ground=[('出生点',0,81,.8),('水渠口',-6,79.5,1.4),('点灯人的石碑',6.5,76,.7),('笔记石',0,51.2,.6),('拍照石',9.6,46.6,.6),('合影位置',0,46.5,2.6)],
 deck=[('中央苗床',0,-22.6,1.1),('雾里坐下的地方',0,-25.6,.6)],
 glass=[('玻璃小温室',-23.4,-14.6,1.9),('踢球点',-18.6,-14.8,.5),('藤架',-20.6,-17.4,.8),('实验一',-16.6,-10.2,.9),('水槽出口',-25.4,-10.4,.6),('放小苗的石台',-20.4,-7.6,.6)],
 wheel=[('水车',-24.2,-50.4,1.7),('石水槽盘',-18.6,-51.2,1.7),('看台（甲寻）',-14.8,-49.2,.7),('实验二',-16.4,-45.2,.9),('接藤的木桩',-21.0,-42.6,.5),('拉绳',-24.6,-46.6,.5)],
 cherry=[('樱花树',24.2,-14.8,1.0),('石琴',17.0,-9.4,.9),('会跳的树根',21.6,-7.4,.6),('四片花瓣石',20.0,-16.6,1.3),('站着看花枝',21.2,-11.6,.5)],
 gear=[('石头小屋',23.4,-51.0,2.0),('小门',21.2,-48.6,.5),('大鼓',16.4,-46.6,.8),('大灯',20.4,-42.8,.8),('铜喇叭',15.6,-50.6,.5)])
bad=[]
def ck(ok,msg):
    if not ok: bad.append(msg)
d=lambda a,b: math.dist(a,b)
for k,c in ISLES.items():
    ck(d(c,TREE)-DECK_R-ISLE_R>=6,f'{k} 离平台太近')
    for k2,c2 in ISLES.items():
        if k<k2: ck(d(c,c2)-2*ISLE_R>=12,f'{k}-{k2} 太近')
for zone,L in OBJ.items():
    for n,x,z,r in L:
        if zone in ISLES: ck(d((x,z),ISLES[zone])+r<=ISLE_R-.05,f'{n} 出了小岛 {d((x,z),ISLES[zone])+r:.2f}')
        elif zone=='deck': ck(TRUNK_R+.4<=d((x,z),TREE)-r and d((x,z),TREE)+r<=DECK_R,f'{n} 不在平台上')
        else: ck(GROUND[0]<x-r and x+r<GROUND[1] and GROUND[2]<z-r and z+r<GROUND[3] and d((x,z),PIT)-r>=PIT_R+.8,f'{n} 位置不对')
    for a,b in itertools.combinations(L,2): 
        g=d(a[1:3],b[1:3])-a[3]-b[3]; ck(g>=.75 or {a[0],b[0]}=={'石头小屋','小门'} or zone=='deck',f'{a[0]} 和 {b[0]} 只隔 {g:.2f} 米')
SEAT=[(PIT[0]+RING_R*math.sin(math.radians(RING_OFF+45*i)),PIT[1]+RING_R*math.cos(math.radians(RING_OFF+45*i))) for i in range(8)]
for s in SEAT:
    for n,x,z,r in OBJ['ground']: ck(d(s,(x,z))-r-.8>=.6,f'叶子石座和 {n} 太近')
bridge=d(ISLES['glass'],TREE)-DECK_R-ISLE_R; gap=d(ISLES['glass'],ISLES['wheel'])-2*ISLE_R
print(f'树根桥长 {bridge:.1f} 米（四座一样）；左右两对小岛之间的空隙 {gap:.1f} 米；石座相邻 {d(SEAT[0],SEAT[1]):.1f} 米')
# ---- 石水槽 3×3：I 直的、L 弯的，汤团推一下转 90 度。水从左上角左边进，从右下角下边出
DIR=dict(U=(-1,0),D=(1,0),L=(0,-1),R=(0,1)); OPP=dict(U='D',D='U',L='R',R='L')
SH=dict(I=['LR','UD'],L=['UR','RD','DL','LU'])
GRID=['LIL','LLI','ILL']; START=[[0,1,2],[2,0,0],[1,3,1]]    # 每块石头一开始的方向（在 SH 里的序号）
def flow(rot):
    r,c,frm,path=0,0,'L',[]
    while True:
        if not(0<=r<3 and 0<=c<3) or (r,c) in path: return None,path
        s=SH[GRID[r][c]]; o=s[rot[r][c]%len(s)]
        if frm not in o: return None,path
        path.append((r,c)); to=o.replace(frm,'')
        if (r,c)==(2,2) and to=='D': return path,path
        r+=DIR[to][0]; c+=DIR[to][1]; frm=OPP[to]
sol={}
for combo in itertools.product(*[range(len(SH[GRID[r][c]])) for r in range(3) for c in range(3)]):
    rot=[list(combo[i*3:i*3+3]) for i in range(3)]; p,_=flow(rot)
    if p:
        push=sum((rot[r][c]-START[r][c])%len(SH[GRID[r][c]]) for r,c in p); key=tuple(p); sol[key]=min(push,sol.get(key,99))
print('石水槽：通路',len(sol),'条'); [print('  ',' → '.join(f'{r+1}行{c+1}列' for r,c in p),'要推',n,'下') for p,n in sol.items()]
ck(len(sol)==1,'石水槽的通路不是唯一'); ck(flow(START)[0] is None,'石水槽一开始就通了')
# ---- 线索拼图：派派看见先后和符号，北北摸到敲几下
SEE=['月','叶','星','月']; FEEL=[1,2,1,2]; tune=''.join(s*n for s,n in zip(SEE,FEEL)); print('大树的歌：','、'.join(s*n for s,n in zip(SEE,FEEL)),f'（{len(tune)} 下）')
ck(len(set(SEE))==3 and len(set(FEEL))==2,'线索太单一')
# ---- 报本领分组：每块路牌两个图案，八个人正好分完
SIGN=dict(glass=('一本书','足球'),wheel=('大力气','弯弯的路'),cherry=('放大镜','音符'),gear=('矮洞','小鼓'))
CAN=dict(佑佑='一本书',欧弟='足球',汤团='大力气',甲寻='弯弯的路',派派='放大镜',北北='音符',甲溯='矮洞',涵涵='小鼓')
for k,(a,b) in SIGN.items(): ck({n for n,v in CAN.items() if v in(a,b)}==set(WHO[k].split()),f'{k} 路牌对不上人')
# ---- 互相帮忙的先后：任何顺序都不会卡死
NEED={'glass1':[],'wheel1':[],'cherry1':[],'gear1':[],'glass2':['glass1','wheel1'],'wheel2':['wheel1','glass1'],'cherry2':['cherry1','gear1'],'gear2':['gear1','cherry1']}
def stuck(done):
    if len(done)==8: return False
    n=[k for k in NEED if k not in done and all(q in done for q in NEED[k])]
    return not n or any(stuck(done|{k}) for k in n)
ck(not stuck(frozenset()),'互相帮忙会卡死')
# ---- 开头的林间小路（和 ch7_layout.ts 的 TRAIL、EDGES 一致）：空地不挨着，小路不穿过别的空地，每个岔口只有一条通
TR=[(0,152,4),(0,140,3.1),(-9,131,3.3),(8.5,132.5,2.4),(-8,119.5,3.1),(1.5,111.5,3.3),(-16,112.5,2.4),(3,101,3.8),(-5,93,3.3),(4.6,89.8,2.2),(13,96.4,2.4)]; ED=[(0,1),(1,2),(1,3),(2,4),(4,5),(4,6),(5,7),(7,8),(7,9),(7,10),(8,-1)]; TW=2.4
import re as _re, pathlib as _pl
_src=(_pl.Path(__file__).parent.parent/'src/level/ch7_layout.ts').read_text(); _t=[(float(a),float(b),float(c)) for a,b,c in _re.findall(r'at: \[(-?[\d.]+), (-?[\d.]+)\], r: ([\d.]+)',_src)]; ck(_t==[tuple(map(float,q)) for q in TR],'小路坐标和 ch7_layout.ts 不一样')
_e=[tuple(map(int,q)) for q in _re.findall(r'\[(\d+), (-?\d+)\]',_src[_src.index('EDGES = (['):_src.index('] as [number, number][]).map(([a, b])')])]; ck(_e==ED,'小路的连法和 ch7_layout.ts 不一样')
def seg(p,a,b):
    L=(b[0]-a[0])**2+(b[1]-a[1])**2; u=max(0,min(1,((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/L)); return d(p,(a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1])))
END=lambda i: (0,84.1) if i<0 else TR[i][:2]
for i,j in itertools.combinations(range(len(TR)),2): ck(d(TR[i][:2],TR[j][:2])-TR[i][2]-TR[j][2]>=2,f'小路的空地 {i} 和 {j} 太近')
for a,b in ED:
    for i,n in enumerate(TR):
        if i not in(a,b): ck(seg(n[:2],END(a),END(b))-n[2]-TW/2>=1,f'小路 {a}-{b} 穿过空地 {i}')
ck({b for a,b in ED if a in(1,4,7)}=={2,3,5,6,8,9,10} and not any(a in(3,6,9,10) for a,b in ED),'岔口的死路没堵住')
T=dict(lead=2,pit=2.5,pairs=2,glass=5,wheel=6,cherry=3.5,gear=3.5,fog=2,paipai=1.5,plant=3,ring=1.5,pull=1.5,done=2.5); print('合计',sum(T.values()),'分钟')
print('全部通过' if not bad else '没通过：\n  '+'\n  '.join(bad))
if len(sys.argv)>1:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib import font_manager as fm; from matplotlib.patches import Circle,Rectangle,FancyArrowPatch
    from fontTools.ttLib import TTCollection
    import os
    fp='/tmp/sc.otf'
    if not os.path.exists(fp):
        for f in TTCollection('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc').fonts:
            if 'SC' in f['name'].getDebugName(1): f.save(fp); break
    fm.fontManager.addfont(fp); plt.rcParams['font.family']=fm.FontProperties(fname=fp).get_name(); plt.rcParams['axes.unicode_minus']=False
    fig,(A,B)=plt.subplots(1,2,figsize=(19,11.2),gridspec_kw=dict(width_ratios=[1.34,1]),facecolor='#fbf6e8')
    for ax in(A,B): ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]
    A.set_facecolor('#dfe8f4'); B.set_facecolor('#cfe3bd')
    COL=dict(glass='#a9d18e',wheel='#dbe9f6',cherry='#f6cbd8',gear='#e6d2ab')
    lab=lambda ax,x,z,t,s=9.5,c='#22342c',**k: ax.text(x,z,t,ha='center',va='center',fontsize=s,color=c,zorder=9,**k)
    for k,c in ISLES.items():
        L=d(c,TREE); ux,uz=(c[0]-TREE[0])/L,(c[1]-TREE[1])/L; p,q=(TREE[0]+ux*DECK_R,TREE[1]+uz*DECK_R),(c[0]-ux*ISLE_R,c[1]-uz*ISLE_R)
        A.plot([p[0],q[0]],[p[1],q[1]],color='#8a5c34',lw=15,solid_capstyle='butt',zorder=2); A.plot([p[0],q[0]],[p[1],q[1]],color='#c79a62',lw=9,solid_capstyle='butt',zorder=3)
        A.add_patch(Circle(c,ISLE_R,fc=COL[k],ec='#6d5a3f',lw=2,zorder=4)); up=c[1]>TREE[1]; lab(A,c[0],c[1]+(8.6 if up else -8.6),f'{NAMES[k]}　{WHO[k]}',15,'#6b2f10')
        for n,x,z,r in OBJ[k]: A.add_patch(Circle((x,z),r,fc='#fffaf0',ec='#7a6648',lw=1.2,zorder=6)); lab(A,x,z+(r+.62 if n not in('小门',) else -r-.5),n)
    A.add_patch(Circle(TREE,DECK_R,fc='#bfdc93',ec='#6d5a3f',lw=2,zorder=4)); A.add_patch(Circle(TREE,TRUNK_R,fc='#8a5c34',ec='#5b3a1e',lw=2,zorder=6)); lab(A,*TREE,'大树',17,'#fff3d0'); lab(A,TREE[0],TREE[1]-6.6,'大树下的平台',12)
    for n,x,z,r in OBJ['deck']: A.add_patch(Circle((x,z),r,fc='#fff2b8',ec='#b98a1c',lw=1.4,zorder=7)); lab(A,x+(2.9 if n=='中央苗床' else 3.9),z,n,10.5)
    for a,b,t,rad,dx in((ISLES['glass'],ISLES['wheel'],'长藤 →\n← 水',.0,-4.6),(ISLES['cherry'],ISLES['gear'],'歌声 →\n← 灯光',.0,4.6)):
        x=a[0]; A.add_patch(FancyArrowPatch((x-.9,a[1]-ISLE_R-1.7+2.2),(x-.9,b[1]+ISLE_R+1.6-1.2),arrowstyle='-|>',mutation_scale=22,lw=3,color='#d0632a',zorder=8)); A.add_patch(FancyArrowPatch((x+.9,b[1]+ISLE_R+1.6-1.2),(x+.9,a[1]-ISLE_R-1.7+2.2),arrowstyle='-|>',mutation_scale=22,lw=3,color='#2a78b0',zorder=8)); s,u=t.split('\n'); lab(A,x-.9+dx*.0-2.9,-30,s.replace(' →',''),13,'#a8440f'); lab(A,x+.9+2.9,-30,u.replace('← ',''),13,'#1b5a8a')
    A.set_xlim(-31,31); A.set_ylim(-60,0); A.set_title('天上：大树和四座小岛（上面是往前走的反方向）'.replace('（上面是往前走的反方向）',''),fontsize=18,color='#3a2a14',pad=12)
    x0,x1,z0,z1=GROUND; B.add_patch(Rectangle((x0,z0),x1-x0,z1-z0,fc='#a9cf82',ec='#6d5a3f',lw=2)); B.add_patch(Circle(PIT,PIT_R,fc='#5b4029',ec='#3a2715',lw=3)); lab(B,*PIT,'大圆坑\n（不能走）',15,'#fff0d0')
    ORDER=['汤团','派派','佑佑','涵涵','甲溯','甲寻','北北','欧弟']
    for (x,z),n in zip(SEAT,ORDER): B.add_patch(Circle((x,z),.8,fc='#ffe08a',ec='#b98a1c',lw=1.8)); lab(B,PIT[0]+(x-PIT[0])*1.27,PIT[1]+(z-PIT[1])*1.27,n,13,'#6b2f10')
    for n,x,z,r in OBJ['ground']: B.add_patch(Circle((x,z),r,fc='#fffaf0',ec='#7a6648',lw=1.2)); lab(B,x,z+r+.75 if n!='合影位置' else z,n,11)
    B.set_xlim(-20,20); B.set_ylim(40,86); B.set_title('地面：岛中央的大圆坑（开头和结局）',fontsize=18,color='#3a2a14',pad=12)
    for ax,x,z in((A,-29.5,-1.2),(B,-18.5,85.2)): ax.plot([x,x+10],[z,z],color='#3a2a14',lw=3); ax.text(x+5,z-.5,'10 米',ha='center',va='bottom',fontsize=11)
    for ax in(A,B): ax.invert_yaxis()
    fig.tight_layout(); fig.savefig(sys.argv[1],dpi=88); print('图',sys.argv[1])
sys.exit(1 if bad else 0)
