"""把第七章的全部文字排成给人看的清单：python3 list.py <extract.cjs 出的 tsv> <输出.md>"""
import re,sys,html
N=dict(beibei='北北',hanhan='涵涵',oudi='欧弟',paipai='派派',tangtuan='汤团',youyou='佑佑',jiaxun='甲寻',jiashuo='甲溯',null='（旁白字幕，不配音）')
SEC=[('ch7_lead','一、佑佑提灯带路'),('ch7_pit','二、大圆坑、被带上天'),('ch7_pairs','三、分组'),('ch7_teams','四、换岛互送'),('ch7_glass','五、小温室'),('ch7_wheel','六、雪地水车'),('ch7_cherry','七、樱花石琴'),('ch7_gear','八、齿轮小门'),('ch7_fog','九、雾醒了、走进雾里'),('ch7_plant','十、种下小苗'),('ch7_pull','十一、八个石座、一起拉'),('ch7_photo','十二、天亮、合影'),('chapter7_play','十三、整章通用'),('ch7_tests','两个实验（面板上的字）'),('ch7_notes','实验笔记（面板上的字）'),('ch7_hints','三级提示（按 H，或者卡住一会儿；三句一组，越往后越直接）')]
R={}
for l in open(sys.argv[1],encoding='utf-8'):
    q=l.rstrip('\n').split('\t')
    if len(q)>2 and ':' in q[0]: f,ln=q[0].split(':',1); R.setdefault(f,[]).append((int(ln),q[1],q[2]))
def clean(t):
    t=t.strip("'`"); t=re.sub(r'<br>',' / ',t); t=re.sub(r'<[^>]*>','',t); t=re.sub(r'\$\{[^{}]*(\{[^{}]*\}[^{}]*)*\}','＿',t); return re.sub(r'\s+',' ',html.unescape(t)).strip().replace('|','／')
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import lines as V
W={}
for l in V.all_lines(sys.argv[1]): W.setdefault(l['text'],[]).append(l['character'])
def who(c,x):   # 谁说：和配音用的是同一张表（lines.py），免得两边对不上
    if re.search(r"\.(?:now|then)\((null)\)$",c): return N['null']
    m=re.match(r"^\[(\w+)\]$",c) or re.search(r"\.(?:now|then|say|set)\('(\w+)'\)$",c) or re.match(r"^one\('(\w+)'\)$",c)
    if x in W and m and m[1] in N: return N[m[1]]
    k=x if x in W else '「'+x+'」' if '「'+x+'」' in W else None
    if k: L=W[k]; return N[L[0]] if len(L)==1 else '当时操作的人（'+'、'.join(N[i] for i in L)+'）'
    m=m or re.search(r"\('(\w+)'\)$",c) or re.match(r"^\.(\w+)$",c)
    return N.get(m[1]) if m else None
if __name__=='__main__':
    out=[]; tot=say=0
    for f,name in SEC:
        if f not in R: continue
        D=[];U=[];seen=set()
        for ln,c,t in R[f]:
            if '<svg' in t: continue
            x=clean(t)
            if not re.search('[\u4e00-\u9fff]',x) or (c,x) in seen: continue
            seen.add((c,x)); w=who(c,x); tot+=1
            if w: D.append((w,x)); say+=1
            else: U.append(x)
        out.append(f'\n## {name}\n')
        if D: out+=['| 谁说 | 台词 |','|---|---|']+[f'| {w} | {x} |' for w,x in D]
        if U: out.append('\n界面上的字：'+'；'.join(dict.fromkeys(U)))
    open(sys.argv[2],'w').write('\n'.join(out)+'\n'); print(tot,'条，台词',say)
