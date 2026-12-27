"""第五章要配音的全部台词。python3 lines.py <extract.cjs 出的 ch5.tsv> <输出 lines.json>
say = 念出来的话：字幕里写着按键的，念的时候不念按键；多音字用同音字代替，免得念错。"""
import re,json,sys
FOUR='beibei hanhan oudi paipai'.split(); IDS=FOUR+'tangtuan youyou jiaxun jiashuo'.split(); B,H,O,P,T,Y,X,S=IDS
SKIP='ch5_envbase ch5_art ch5_kit ch5_sakura ch5_sound ch5_look ch5_world ch5_tests ch5_notes ch5_hud ch5_mirror ch5_petals'.split()
# 「当时操作的人」说的话：不会由谁来说（那个人会做这件事，走不到这一句）
NOT={'我不会弹。北北会！':[B],'让北北来弹。':[B],'这面鼓好大。涵涵最会敲鼓，让她来！':[H],'我一走近，它们的耳朵就动。北北脚步最轻。':[B],'派派说她想试试，让她来。':[P],'派派的手最轻，让她来吧。':[P],
 '是手写的英文，弯弯的。欧弟看得懂！':[H,P,O],'纸又黄又脆……让欧弟来看看。':[B,H,O],'书破了五个洞。英文要问欧弟！':[B,P,O],'是英文。让欧弟来看看。':[O,B,H,P],'这次听北北的。':[B]}
ONLY={'是手写的英文，弯弯的。欧弟看得懂！':[H],'纸又黄又脆……让欧弟来看看。':[B],'书破了五个洞。英文要问欧弟！':[P],'鼓声稳住了！':[H],'……我也加进来了。':[B],'呜——！我是最低的那根！':[O],'呜！我是最高的那根！':[P],'横条变红就敲，敲两下！':[H],'横条变红就吹，吹两下！':[O,P],'我跟着涵涵的鼓，慢一点。':[O,P],'没关系，再听一听鼓声。':[H,O,P]}
for _t in ('咔嚓！踩到树枝了……要脚步最轻的人来。','它们围着树，我挤不进去。','围得紧紧的，谁也挤不进去。'): NOT.setdefault(_t,[]).append(B)
DYN=[([P],['这棵树上也有一页谱子！','又亮出一页谱子！','没关系，慢慢来。']),([B],['不是这个……再听一次。','三','二','一']),([O],['我来这里的时候，大树还会唱歌。','现在它的歌丢了，花也不肯开。','不要跑，小耳朵在附近睡觉。','敲三下，安静地等。','会听的人，才找得到路。','lost，丢了。','open，打开。','sleeping，在睡觉。','silence，安静。','listen，听。','silver，银色的。','late，迟到。']),(FOUR,['才敲了一下。从头再敲。','才敲了两下。从头再敲。']),([H],['还差一棵樱花树，去看看！','还差两棵樱花树，去看看！']),(FOUR,['还差一块碎片。','还差两块碎片。','还差三块碎片。']),(FOUR,['照到水里去了。','照到远处的大树了。','照回来啦，不是这边。']),
 (FOUR,['这个圈是涵涵的。','这个圈是北北的。','这个圈是欧弟的。','这个圈是派派的。']),([P],['石头亮了，看好顺序，照着敲。','第二页！','最后一页，有四下。'])]
SAY={
 '嘘……它 sleeping 了。':'嘘，它 sleeping 了。','不按 Shift，慢慢走进雾里。':'不要跑，慢慢走进雾里。','往花瓣飘来的那边走，再按 E。':'往花瓣飘来的那边走，再敲一下风铃。',
 '换欧弟，走到书架旁按 E。':'换欧弟，走到书架旁边看一看。','在门前按 E 敲三下，站着别动。':'在门前敲三下，站着别动。','换涵涵，走到大鼓旁按 E。':'换涵涵，走到大鼓旁边。','横条变红就按 F，一共三次。':'横条变红就敲鼓，一共三次。',
 '换北北，走到樱花树下按住 E。':'换北北，走到樱花树下，打开盖子。','换欧弟，横条变红就按 Q。':'换欧弟，横条变红就踢球。','走到架子旁按 E，三根都吹一吹。':'走到架子旁边，三根都吹一吹。','换北北，走到石头琴旁按 E。':'换北北，走到石头琴旁边坐下。',
 '让北北回到石头琴旁，按 E。':'让北北回到石头琴旁边坐下。','换派派，按 Q 找反光。':'换派派，找一找反光。','走到发亮的碎片旁，按 E。':'走到发亮的碎片旁边，捡起来。','走到木框旁边，按 E。':'走到木框旁边，把碎片放回去。','在镜子旁按 E，照亮对面的灯笼。':'在镜子旁边转一转，照亮对面的灯笼。',
 '换欧弟，按 Q 踢开灯笼盖。':'换欧弟，踢开灯笼盖。','走到小鼓旁按 E，三种都试试。':'走到小鼓旁边，三种都试试。','换派派，走到它前面按住 E。':'换派派，走到它前面，轻轻按住它的肚皮。','走到每条大树根旁，按 E 撒花瓣。':'走到每条大树根旁边，撒一把花瓣。',
 '走到亮着的圈里，按 E。':'走到亮着的圈里。','换北北，按 F 开始数拍子。':'换北北，开始数拍子。','看着 3、2、1，数到 1 就按 F。':'三，二，一，数到一，就敲下去。','走到有字的石头旁，按 E。':'走到有字的石头旁边，看一看。',
 '……':'嗯。','呜——！我是最低的那根！':'呜！我是最低的那根！'}
FIX=[('数拍子','属拍子'),('谁来数','谁来属'),('数到','属到'),('应了一声','映了一声'),('长长的','常常的'),('转一转','赚一赚'),('踢得准','踢的准'),('听得见','听的见'),('看得懂','看的懂'),('脚步最轻','脚步最轻')]
def spoken(t):
    s=SAY.get(t,t); s=re.sub(r'（[^）]*）','',s); s=re.sub(r'[「」]','',s); s=re.sub(r'^……','',s)
    for a,b in FIX: s=s.replace(a,b)
    s=re.sub(r'(?<=[\u4e00-\u9fff，。！？…—]) +| +(?=[\u4e00-\u9fff，。！？…—])','',s)
    s=s.replace('——！','！').replace('——','，').replace('……','，').replace('：','，').replace('；','，').replace('？！','？').replace('，，','，'); s=re.sub(r'，([。！？])',r'\1',s); s=re.sub(r'([！？。])，',r'\1',s); s=s.strip('，'); return s if s[-1] in '。！？' else s+'。'
key=lambda t: re.sub(r"[\s，。、；：！？…—,.;:!?“”\"'（）()《》「」·~～]","",re.sub(r"[（(][^）)]*[）)]","",t))
def src(tsv):
    o=[]
    for l in open(tsv,encoding='utf-8'):
        q=l.rstrip('\n').split('\t')
        if len(q)<3 or ':' not in q[0]: continue
        f=q[0].split(':')[0]; c,t=q[1],q[2]
        if f in SKIP or t[0]=='`' or t[0]!="'": continue
        t=t[1:-1]
        if '<' in t or t.startswith('（') or not re.search('[\u4e00-\u9fffA-Za-z]',t): continue
        m=re.match(r"^\[(\w+)\]$",c) or re.search(r"\.(?:now|then)\('(\w+)'\)$",c)
        if c in('.ok','.ask') and f=='ch5_gate': o.append(([O],t)); continue
        if t=='是英文。让欧弟来看看。': continue
        if m and m[1] in IDS: o.append(([m[1]],t))
        elif c.startswith("one('"): o.append(([c[5:-2]],t))
        elif re.search(r"\.(now|then)\((w|P\.g\.active|this\.g\.active|g\.active|who|id|c|G\.who)\)$",c) or 'this.missed' in c or 'this.again' in c: o.append((None,t))
        elif re.search(r"\.(hanhan|beibei|oudi|paipai)$",c) and f=='chapter5_play': o.append(([c[1:]],t))
    return o
def all_lines(tsv):
    seen=set(); o=[]
    for ws,t in src(tsv)+[(ws,t) for ws,L in DYN for t in L]:
        for w in ONLY.get(t) or ws or [i for i in FOUR if i not in NOT.get(t,[])]:
            k=w+'|'+key(t)
            if k in seen or not key(t): continue
            seen.add(k); o.append(dict(id=f'ch5_{len(o)+1:03d}',character=w,text=t,say=spoken(t)))
    return o
if __name__=='__main__':
    L=all_lines(sys.argv[1]); json.dump(L,open(sys.argv[2],'w'),ensure_ascii=False,indent=0); from collections import Counter; print(len(L),Counter(l['character'] for l in L),sum(len(l['say']) for l in L))
    if len(sys.argv)>3: [print(l['character'],l['text'],'→',l['say']) for l in L if re.search(r'[A-Za-z0-9\[]',l['say'])]
