"""第六章要配音的全部台词。python3 lines.py <extract.cjs 出的 ch6.tsv> <输出 lines.json> [看]
say = 念出来的话：字幕里写着按键的，念的时候不念按键；多音字用同音字代替，免得念错。"""
import re,json,sys
FOUR='tangtuan paipai jiaxun jiashuo'.split(); IDS=FOUR+'hanhan youyou beibei oudi'.split(); T,P,X,S,H,Y,B,O=IDS
SKIP='ch6_layout ch6_art ch6_mat ch6_fx ch6_sound ch6_look ch6_world ch6_state ch6_tests ch6_notes ch6_hud ch6_reason'.split()
# 「当时操作的人」说的话：不会由谁来说（那个人会做这件事，走不到这一句）
NOT={'冰里有东西。让派派来哈气！':[P],'让汤团想一想，谁坐，谁拉。':[T],'风往上吹。谁最轻？':[S],'头发都吹起来了，可是飞不起来。':[S],'一本空白的本子……让汤团来看看。':[T],'裂得好厉害。让派派仔细看看。':[P],'它一直挥手，我不敢过去……':[P],'门缝好低，让甲溯来看。':[S],'汤团，你想到什么了？':[T],'这把锁全是霜，让派派来擦。':[P],'找路，甲寻最会。':[X],'两把锁都好了，甲寻来喊！':[X],'洞口好矮，小不点甲溯，看你的！':[S],
 '大家都看着甲寻。':[X],'这次口令，甲寻来喊。':[X],'日记是派派收着的，她来还。':[P],'窗上全是霜，里面看不清。让派派来！':[P],'派派看过里面，让她来接。':[P]}
ONLY={'早了一点！等风最大的时候。':[S],'慢了一点！等下一阵风。':[S],'飞起来啦——！':[S],'我站到风口上试试！':[S],'先让派派看看裂开的水管。':[T],'等一等，让我想一想。':[T],'三页日记，还没找齐。':[T],'两种印子叠在一起了。派派看得清！':[X,S],'光看一个数字不够，再找一个！':[X],'这里分不清。绕过去再看一个数字。':[T]}
DYN=[([T],[f'风好大！滑回来{n}格。这里记下来。' for n in '一两三四']+['转了 1 个，旁边有 1 个风口。','转了 2 个，旁边有 2 个风口。']),([X],['三','二','一']),
 # 支线：现拼出来的、按情况换人说的
 ([T],['我能拉起 4 格！','又一块！和刚才那块能拼上。','四块都齐了！拼成一片叶子啦！']),([X],['我能拉起 3 格！']),([P],['我能拉起 2 格！','是岛之碎片！先收好。','第三块！还缺一个角。','一团毛线。不是它。','一只旧手套。不是它。','一片干叶子。不是它。','空的，什么也没有。']),([S],['我能拉起 1 格！']),([B],['亮了！小苗也看见了。']),([O],['一半啦！再来再来！']),([Y],[f'又亮起来了！还差 {n} 盏。' for n in range(1,8)])]
CN='零一两三四五六七'
SAY={**{f'我能拉起 {n} 格！':f'我能拉起{CN[n]}格！' for n in range(1,5)},**{f'又亮起来了！还差 {n} 盏。':f'又亮起来了！还差{CN[n]}盏。' for n in range(1,8)},
 '换派派，按住 E 哈一口气。':'换派派，走到水车旁边，哈一口气。','亮起来的雪堆，走过去按 E。':'走到亮起来的雪堆旁边，把雪拨开。','换甲溯站上去。横条变红，就按 F！':'换甲溯站上去。横条一变红，就按下去！','四个人轮流去木架子旁按 E。':'四个人轮流去木架子旁边，拉一下。','我 3 格，弟弟 1 格，加起来 4 格。':'我三格，弟弟一格，加起来四格。','数到 1 的时候，按 F。':'数到一的时候，按下去。','按 F 开始数。数到 1，再按一次 F。':'先开始数。数到一，再按一次。',
 '走到篮子旁边按 E。':'走到篮子旁边来。','走到柜子前面按 E。':'走到柜子前面，仔细看。','按 R，把画转半圈看看。':'把画转半圈看看。','选绿框的抽屉，按 E 拉开。':'选绿框的抽屉，把它拉开。','走到杯子架旁边按 E。':'走到杯子架旁边，看一看。','（上面）走到门口按 E，我们拉你上来！':'走到门口，我们拉你上来！','看见灯就靠过去，按 A 或 D。':'看见灯，就靠过去。',
 '……':'嗯。','换汤团，走到墙边按 E。':'换汤团，走到墙边，拿起本子。','换派派，走过去按 Q。':'换派派，走过去仔细看。','换汤团按 Q：雪橇、大圆坑、驯鹿。':'换汤团，打开推理本。先放雪橇，再放大圆坑，最后放驯鹿。','换派派，走到水管旁按 Q。':'换派派，走到水管旁边仔细看。','换汤团按 Q，选「里面的水冻裂的」。':'换汤团，打开推理本，选，里面的水冻裂的。',
 '走到小桌旁按 E，三个都冻一冻。':'走到小桌旁边，三个都冻一冻。','换派派，走到小冰窗前按住 E。':'换派派，走到小冰窗前面，哈一口气。','换派派，走到木台前按 E。':'换派派，走到木台前面，开始接水管。','走到长桌旁按 E，三根都试试。':'走到长桌旁边，三根都试试。','走到水桶旁按 E，留一点空。':'走到水桶旁边倒水，记得留一点空。',
 '换汤团，走到把手旁按 E。':'换汤团，走到把手旁边，扳下来。','走到亮起来的小桌旁按 E。':'走到亮起来的小桌旁边，读一读日记。','换汤团按 Q：鹿、熊、狐狸。':'换汤团，打开推理本。先鹿塔，再熊塔，最后狐狸塔。','换我哥哥，站上石头按 F。':'换我哥哥，站上石头喊口令。','横条一变红，就按 F。':'横条一变红，就按下去。','去亮起来的那一边，按 F 蹲下。':'去亮起来的那一边，蹲下来。',
 '快按 E，抓住弟弟！':'快，抓住弟弟！','按 E，回头喊一声。':'回头，喊一声。','按住 W 往前，按 A 按 D 躲开。':'一直往前，看到雪堆就躲开。','按 A，走左边。':'往左，走左边。','按 D，走右边。':'往右，走右边。','换甲溯，去左边、右边各按一次 E。':'换甲溯，去门的左边看一看，再去右边听一听。','换汤团按 Q，选「它在顶门」。':'换汤团，打开推理本，选，它在顶门。',
 '走到门右边的锁旁按 E。':'走到门右边的锁旁边，看一看。','换派派，走到锁旁按住 E。':'换派派，走到锁旁边，哈一口气。','换甲溯，走到矮洞前按 E。':'换甲溯，走到矮洞前面，把雪扫开。','换甲寻按 F，数到 1 再按一次。':'换甲寻喊口令，数到一，就按下去。','换汤团按 Q：冷、裂、挤、顶门。':'换汤团，打开推理本。先是天冷，再是水管冻裂，然后水挤在门后，最后石巨人来顶门。','换派派，走到石巨人旁按 E。':'换派派，走到石巨人旁边，把日记还给它。',
 '起风了！靠着石墙，按 F 蹲下！':'起风了！靠着石墙，快蹲下！','要按 F 蹲下，才抓得稳！':'要蹲下，才抓得稳！','想好是风口，就按 Q 插小旗。':'想好是风口，就插上小旗。','后面几格接歪了，按退格键收回来。':'后面几格接歪了，收回来重新接。',
 '转了 1 个，旁边有 1 个风口。':'转了一个，旁边有一个风口。','转了 2 个，旁边有 2 个风口。':'转了两个，旁边有两个风口。','你们准备好了吗？':'你们，准备好了吗？',}
FIX=[]
def spoken(t):
    s=SAY.get(t,t); s=re.sub(r'（[^）]*）','',s); s=re.sub(r'[「」]','',s); s=re.sub(r'^……','',s)
    for a,b in FIX: s=s.replace(a,b)
    s=re.sub(r'(?<=[\u4e00-\u9fff，。！？…—]) +| +(?=[\u4e00-\u9fff，。！？…—])','',s)
    s=s.replace('——！','！').replace('——','，').replace('……','，').replace('：','，').replace('；','，').replace('？！','？').replace('，，','，'); s=re.sub(r'，([。！？])',r'\1',s); s=re.sub(r'([！？。])，',r'\1',s); s=s.strip('，'); return s if s[-1] in '。！？' else s+'。'
key=lambda t: re.sub(r"[\s，。、；：！？…—,.;:!?“”\"'（）()《》「」·~～]","",re.sub(r"[（(][^）)]*[）)]","",t))
odd=[]
def src(tsv):
    o=[]
    for l in open(tsv,encoding='utf-8'):
        q=l.rstrip('\n').split('\t')
        if len(q)<3 or ':' not in q[0]: continue
        f=q[0].split(':')[0]; c,t=q[1],q[2]
        if f in SKIP or t[0]!="'": continue
        t=t[1:-1]
        if t in('动脑筋','喊口令') or '<' in t or not (re.search('[\u4e00-\u9fff]',t) or t=='……'): continue
        m=re.match(r"^\[(\w+)\]$",c) or re.search(r"\.(?:now|then|say|set)\('(\w+)'\)$",c)
        if m and m[1] in IDS: o.append(([m[1]],t))
        elif c.startswith("one('"): o.append(([c[5:-2]],t))
        elif re.match(r"^\[从正面看",c): o.append(([P],t))
        elif f=='ch6_towers' and t in PG: o.append(([P],'「'+t+'」'))
        elif f=='ch6_towers' and t.endswith('——！'): o.append(([X],t))
        elif f=='ch6_water' and t.startswith('他丢下'): o.append(([P],t))
        elif f=='chapter6_play' and re.match(r"^\.(%s)$"%'|'.join(IDS),c): o.append(([c[1:]],t))
        elif re.search(r"\.(now|then)\((w|P\.g\.active|this\.g\.active|g\.active)\)$",c) or c.startswith('this.push(') or 'this.vague' in c: o.append((None,t))
        elif re.search(r"\.(now|then|say)\(",c) and 'null' not in c: odd.append((q[0],c,t))
    return o
PG=['熊塔要等别的塔送水来，不能第一个开。','水先到鹿塔，再到狐狸塔。','熊塔开好以后，还有一座塔在等水。']
def all_lines(tsv):
    seen=set(); o=[]
    for ws,t in src(tsv)+[(ws,t) for ws,L in DYN for t in L]:
        if t=='我看看……': continue
        for w in ONLY.get(t) or ws or [i for i in FOUR if i not in NOT.get(t,[])]:
            k=w+'|'+key(t)
            if k in seen or not (key(t) or t=='……'): continue
            seen.add(k); o.append(dict(id=f'ch6_{len(o)+1:03d}',character=w,text=t,say=spoken(t)))
    return o
if __name__=='__main__':
    L=all_lines(sys.argv[1]); json.dump(L,open(sys.argv[2],'w'),ensure_ascii=False,indent=0); from collections import Counter; print(len(L),Counter(l['character'] for l in L),sum(len(l['say']) for l in L)); T0={l['text'] for l in L}
    print('没认出来的：',odd); print('说法表里没用上的：',[k for k in list(SAY)+list(NOT)+list(ONLY) if k not in T0])
    if len(sys.argv)>3: [print(l['character'],l['text'],'→',l['say']) for l in L if re.search(r'[A-Za-z0-9\[]',l['say'])]
