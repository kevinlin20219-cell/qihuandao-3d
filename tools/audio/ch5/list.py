"""把第五章的全部文字排成给人看的清单：python3 list.py <extract.cjs 出的 tsv> <输出.md>"""
import re,sys,html
N={'beibei':'北北','hanhan':'涵涵','oudi':'欧弟','paipai':'派派','tangtuan':'汤团','youyou':'佑佑','jiaxun':'甲寻','jiashuo':'甲溯','null':'（旁白字幕，不配音）'}
SEC=[('ch5_arrive','一、樱花小路'),('ch5_bells','二、雾林听风铃'),('ch5_gate','三、羊皮书和木门'),('ch5_pipes','四、三根竹管'),('ch5_harp','五、石头琴'),('ch5_path','六、花瓣路和镜子'),('ch5_drum','七、大鼓肚兽'),('ch5_tree','八、回声巨树'),('chapter5_play','九、整章通用'),('ch5_tests','十、两个实验（面板上的字）'),('ch5_notes','十一、实验笔记（面板上的字）'),('ch5_hints','十二、三级提示（按 H，或者卡住 40 秒；三句一组，越往后越直接）')]
R={}
for l in open(sys.argv[1]):
    q=l.rstrip('\n').split('\t')
    if len(q)>2 and ':' in q[0]: f,ln=q[0].split(':'); R.setdefault(f,[]).append((int(ln),q[1],q[2]))
def clean(t): t=t.strip("'`"); t=re.sub(r'\$\{3 - s\.\w+\.length\}','2',t); t=re.sub(r'\$\{this\.n\}','2',t); t=re.sub(r'<br>',' / ',t); t=re.sub(r'<[^>]*>','',t); t=re.sub(r'\$\{[^{}]*(\{[^{}]*\}[^{}]*)*\}','＿',t); return re.sub(r'\s+',' ',html.unescape(t)).strip().replace('|','／')
out=[]; tot=0; say=0
for f,name in SEC:
    if f not in R: continue
    D=[];U=[];seen=set(); last='谁'
    for ln,c,t in R[f]:
        if '<svg' in t or 'gl_' in t or 'vec' in t: continue
        x=clean(t)
        if not re.search('[\u4e00-\u9fff]',x) or (c,x) in seen: continue
        seen.add((c,x)); m=re.match(r"^\[(\w+)\]$",c) or re.search(r"\.(?:now|then)\('(\w+)'\)$",c) or re.search(r"\.(?:now|then)\((null)\)$",c); w=None
        if m and m.group(1) in N: w=N[m.group(1)]
        elif re.search(r"\.(now|then)\((w|P\.g\.active|this\.g\.active|g\.active|who|id|c|G\.who|S\.)",c) or 'this.missed' in c or 'this.again' in c: w='当时在场的人'
        elif c.startswith("one('"): w=N[c[5:-2]]
        elif c=='[石头亮了，看好顺序，照着敲。]': w='派派'
        elif c=='[照到水里去了。]': w='当时在场的人'
        elif c in('.ok','.ask') or re.match(r"\.'\d",c): w='欧弟（面板上的字）'
        elif re.search(r"\.(hanhan|beibei|oudi|paipai)$",c) and f=='chapter5_play': w=N[c[1:]]
        if w is None and x.startswith('（') : w=N['null']
        if w: D.append((w,x)); say+=1
        else: U.append(x)
        tot+=1
    out.append(f'\n## {name}\n'); 
    if D: out+=['| 谁说 | 台词 |','|---|---|']+[f'| {w} | {x} |' for w,x in D]
    if U: out.append('\n界面上的字：'+'；'.join(dict.fromkeys(U)))
open(sys.argv[2],'w').write('\n'.join(out)+'\n'); print(tot,'条，台词',say)
