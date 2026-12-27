"""第七章要配音的全部台词。python3 lines.py <extract.cjs 出的 ch7.tsv> <输出 lines.json> [看]
say = 念出来的话：字幕里写着按键的，念的时候不念按键。「当时操作的人」说的话，按这时候可能由谁操作，每人录一遍。"""
import re,json,sys,os
IDS='hanhan tangtuan paipai youyou beibei oudi jiaxun jiashuo'.split(); H,T,P,Y,B,O,X,S=IDS; ALL=IDS
SKIP='ch7_layout ch7_art ch7_mat ch7_dress ch7_water ch7_mistart ch7_petals ch7_sound ch7_look ch7_sky ch7_world ch7_state ch7_tests ch7_notes ch7_hud ch7_cast ch7_side ch7_side_isles ch7_crown'.split()  # 支线的句子由 side_list.py 抽（动态拼的也在里面），见 all_lines
TEAM={'ch7_glass':[Y,O],'ch7_wheel':[T,X],'ch7_cherry':[P,B],'ch7_gear':[S,H]}; ISLE={'ch7_glass':'小温室','ch7_wheel':'雪地水车','ch7_cherry':'樱花石琴','ch7_gear':'齿轮小门'}; NEED={'ch7_glass':'水','ch7_wheel':'长藤','ch7_cherry':'灯光','ch7_gear':'歌声'}
FOUR=[T,H,O,X]   # 天亮以后能操作的人（ch7_photo.ts 的 FOUR）
WHO={'树根好像在动……让北北来听。':[P],'敲三块石琴，按 J、K、L。':[B],'北北敲得最好听，让她来。':[P],'按 Q，仔细看看。':[P],'让派派来看，她眼睛尖。':[B],'让汤团来拉。':[X],'敲三下石琴，按 J。':[B],'让北北来敲。':[P],'洞太矮了，我进不去。':[H],'齿轮乱转，要先有鼓声。':[S],'里面还有一扇门，写着字。':[H,S],'门好重，我推不动。':[S],
 '石头比我还高，上面看不见。':[T],'好重！这个得让汤团来推。':[X],'甲寻站上去吧，他会看路。':[T],'水车太重，让汤团来拉。':[X],'就是这座岛，快帮忙！':ALL,'先看看树根那边的石头吧。':FOUR,'这里没有要做的事。':[]}
FIRST={k:v[0] for k,v in TEAM.items()}
DYN=[([P],[s+'那枝！' for s in('左边','中间','右边')]),([H],[f'它朝{ISLE[k]}吹过去了！' for k in('ch7_wheel','ch7_cherry')]+[f'按 G，去{ISLE[k]}。' for k in('ch7_wheel','ch7_cherry')]),([Y],['轻轻一拉，牵牛花就断了。','这根常春藤太短了。']+[f'{c}。' for c in '一二三四五六']+['七……','八！']),
 ([H],['小温室，请佑佑和欧弟。','雪地水车，请汤团和甲寻。','樱花石琴，请派派和北北。','齿轮小门，请涵涵和甲溯。']+[f'{n}，这一块是你的！' for n in('汤团','佑佑','甲溯','北北','派派','甲寻','欧弟')]+['三！','二！','一！']),([X],['三！','二！','一！'])]
for k,w in FIRST.items(): DYN.append(([w],[f'{NEED[k]}到了，快来！',f'这里还缺{NEED[k]}，谁那里有？','我们来啦！','这里都修好啦。','接着做！']))
DYN+=[([Y],['水渠断在这里，没有路了。','一只刺猬在睡觉。嘘……','一圈小蘑菇！可是没有路。','好多萤火虫！可是没有路。']),([X],['对，就是这样！','水往前走了！','我先离开一下。']),([H],['我先离开一下。']),([S],['桥绷紧了，灯也亮了！']),([B],['一下。','两下。','亮了！花又开了。']),([H],['灯一亮，它就醒了！','我来了。']),([P],['灯一亮，它就醒了！','它停下来喘气了……','灯灭了！快，再来一次！','（喇叭里）灯灭了，快来帮忙！']),([T],['灯灭了！快，再来一次！','（喇叭里）灯灭了，快来帮忙！','亮了！它吹不倒我们！','我陪你坐。','又紧了一根！','八根一样紧了！']),([X],['又紧了一根！','八根一样紧了！','跟紧我，弟弟。']),([P],['亮了！花又开了。']),
 ([B],['我给它哼一首歌。']),([Y],['小苗也来了。','桥绷紧了，灯也亮了！']),([O],['它好软啊！','再滑一次！再滑一次！','动了！它下来了一点！','快到了！再来一次！']),([S],['小云，晚安。','再滑一次！再滑一次！','哇——好快！','过了两个！','都过来啦！','动了！它下来了一点！']),([H,T,P],['桥绷紧了，灯也亮了！']),
 ([Y],['这边！看着灯走！','最后一盏！大家快来！']),([S],['我在跑啦！','来啦来啦！'])]
SAY={'哥哥，等等我——':'哥哥，等等我！','站住，按 Q 举起小苗看看。':'站住，举起小苗看看。','走到路灯旁，按 E。':'走到路灯旁边，把它点亮。','走到亮圈里，按 E。':'走到亮圈里，抓住树根。','走到路牌旁按 E，挑两个人。':'走到路牌旁边，挑两个人。','换佑佑，按 Q 翻开书。':'换佑佑，把书翻开。','换欧弟，对准亮圈那种按 Q。':'换欧弟，对准亮圈那种，踢下来。','横条变红，马上按 Q。':'横条一变红，马上踢。','走到木盘旁按 E，都倒一次水。':'走到木盘旁边，都倒一次水。','换佑佑，走到小苗旁按 E。':'换佑佑，走到小苗旁边，浇一点水。',
 '换甲寻，走到看台旁按 E。':'换甲寻，走到看台旁边，站上去。','去亮起来的那块，按 E 推。':'去亮起来的那块，推一下。','走到架子旁按 E，三种都试。':'走到架子旁边，三种都试一试。','走到弯的那根前面，按 E。':'走到弯的那根前面，拉紧它。','换汤团，到水车前按住 E。':'换汤团，到水车前面，用力拉。','换派派，走到小石头旁按 Q。':'换派派，走到小石头旁边，仔细看。','换北北，走到树根旁按 E。':'换北北，走到树根旁边，听一听。','换派派，走到树下按 Q。':'换派派，走到树下，看着花枝。','J 是左边，K 中间，L 右边。':'三块石琴，左边，中间，右边。',
 '换涵涵，横条变红就按 F。':'换涵涵，横条变红就敲。','换甲溯，走到小门前按 E。':'换甲溯，走到小门前面，钻进去。','变绿了，马上按住 D 往前走。':'变绿了，马上往前走。','走到拉杆旁，按 E。':'走到拉杆旁边，拉下来。','换涵涵，在小门前按住 E。':'换涵涵，在小门前面顶住门。','走到转盘前按 E，转到一样。':'走到转盘前面，转到一样。','按 G，换到下一座岛。':'我们去下一座岛。','按 G 过去，汤团按住 E 拉。':'快过去，让汤团用力拉。','按 G 过去换我来，按三下 J。':'快过去，换我来，敲三下石琴。','按住 W，一直往前走。':'别停下，一直往前走。',
 '按 E，陪它坐一会儿。':'陪它坐一会儿。','走到苗床旁，按 E 数一数。':'走到苗床旁边，数一数。','走到苗床旁，按住 E。':'走到苗床旁边，挖一个小坑。','按住 E，横条变红就松手。':'慢慢浇，横条变红就松手。','走到弯树根旁，按 E。':'走到弯树根旁边，滑下去。','走到没亮的石座旁，按 E。':'走到没亮的石座旁边，把东西放上去。','先按 E，问问大家。':'先问问大家。','先按 F 数数，数到「一」再按。':'先数三二一，数到一，就拉。','走到石头旁，按 E。':'走到石头旁边，看一看。','走到平石头旁，按 E。':'走到平石头旁边，把掌机放好。','倒数三下，按 F！':'来，倒数三下！',
 '敲三块石琴，按 J、K、L。':'敲敲看，三块石琴。','月一下，叶两下。星一下，月两下。':'月亮一下，叶子两下。星星一下，月亮两下。','按 Q，仔细看看。':'我来仔细看看。','敲三下石琴，按 J。':'敲三下石琴，把花叫醒。','这里没有要做的事。':'','按 G，去雪地水车。':'快，去雪地水车。','按 G，去樱花石琴。':'快，去樱花石琴。','呀——吼——！':'呀吼！','呼——被它吹回来了！':'呼！被它吹回来了！','去吧——！':'去吧！','敲三块石琴，按 J、K、L。':'敲敲看，三块石琴。'}
SAY.update({'按 E 打开，按亮着的按钮。':'走过去打开，按亮着的按钮。','汤团按 E 一次，换北北按两次。':'汤团拉一次，换北北拉两次。','汤团按 E 三次，换北北按一次。':'汤团拉三次，换北北拉一次。','按 A 或 D，把地图转正。':'转一转，把地图转正。','去亮圈那里，换欧弟按 E 挖。':'去亮圈那里，换欧弟来挖。','走到亮圈里，按 E 插上去。':'走到亮圈里，把纸片插上去。','走到亮圈里，按 E 往外看。':'走到亮圈里，往外面看。','走到亮圈里，按 E 放掌机。':'走到亮圈里，把掌机放好。','在弯树根旁按 E，滑下去。':'在弯树根旁边，滑下去。','走到圆洞旁，按 E 滑下去。':'走到圆洞旁边，滑下去。','走到木台正中间，按 E。':'走到木台正中间，把灯放上去。','走到光柱下面，按 E。':'走到光柱下面，看一看。','走到亮的树洞前，按 E。':'走到亮的树洞前面，走进去。','没事的时候，按 Q 开灯。':'没事的时候，可以把灯打开。'})
def spoken(t):
    t=t.replace('7 号斗','七号斗').replace(' 3 号斗','三号斗')
    if t in SAY: return SAY[t]
    s=re.sub(r'（[^）]*）','',t); s=re.sub(r'[「」]','',s); s=re.sub(r'^……','',s)
    # 按键不念：把「按 E」这一小段去掉，前面那句照念
    s=re.sub(r'[，。]?按住? ?\[?[A-Z]\]?(?=[。！]|$)','',s)
    s=s.replace('——！','！').replace('——','，').replace('……','，').replace('：','，').replace('；','，').replace('，，','，'); s=re.sub(r'，([。！？])',r'\1',s); s=re.sub(r'([！？。])，',r'\1',s); s=s.strip('，'); return s if s[-1:] in list('。！？') else s+'。'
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
        if '<' in t or not re.search('[\u4e00-\u9fff]',t): continue
        if f=='ch7_photo' and ('第' in t and t.endswith('章') or t.startswith('「')): continue
        if t in WHO: o.append((WHO[t],t)); continue
        m=re.match(r"^\[(\w+)\]$",c) or re.search(r"(?:now|then|say|h)\('(\w+)'\)$",c) or re.match(r"^\.(%s)$"%'|'.join(IDS),c)
        if m and m[1] in IDS and not re.search(r'\[[A-Z]\]',t): o.append(([m[1]],t))
        elif re.search(r"\.(now|then)\(",c) and f in TEAM and 'null' not in c: o.append((TEAM[f],t))
        elif re.search(r"\.(now|then|say)\(",c) and 'null' not in c and t not in {x for _,L in DYN for x in L}: odd.append((q[0],c,t))
    return o
def all_lines(tsv):
    seen=set(); o=[]
    sd=os.path.join(os.path.dirname(os.path.abspath(tsv)),'side_lines.json'); side=[([w],t) for w,t in json.load(open(sd))] if os.path.exists(sd) else []
    side+=[(ALL,'我先离开一下。'),(ALL,'我看看……')]   # 谁都可能说
    for ws,t in src(tsv)+[(ws,t) for ws,L in DYN for t in L]+side:
        for v in ([t.replace('*',n) for n in NEED.values()] if '*' in t else [t]):
            for w in ws:
                k=w+'|'+key(v)
                if k in seen or not key(v) or not spoken(v): continue
                seen.add(k); o.append(dict(id=f'ch7_{len(o)+1:03d}',character=w,text=v,say=spoken(v)))
    return o
if __name__=='__main__':
    L=all_lines(sys.argv[1]); json.dump(L,open(sys.argv[2],'w'),ensure_ascii=False,indent=0); from collections import Counter; print(len(L),Counter(l['character'] for l in L),sum(len(l['say']) for l in L)); T0={l['text'] for l in L}
    print('没认出来的：',*odd,sep='\n'); print('表里没用上的：',[k for k in list(SAY)+list(WHO) if k not in T0])
    if len(sys.argv)>3: [print(l['character'],l['text'],'→',l['say']) for l in L if re.search(r'[A-Za-z0-9\[]',l['text']+l['say'])]
