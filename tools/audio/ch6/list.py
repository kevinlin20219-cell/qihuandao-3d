"""把第六章的全部文字排成给人看的清单：python3 list.py <extract.cjs 出的 tsv> <输出.md>"""
import re,sys,html
N=dict(beibei='北北',hanhan='涵涵',oudi='欧弟',paipai='派派',tangtuan='汤团',youyou='佑佑',jiaxun='甲寻',jiashuo='甲溯',null='（旁白字幕，不配音）')
SEC=[('ch6_arrive','一、雪山上的红房子'),('ch6_tracks','二、雪地脚印（推理）'),('ch6_crack','三、裂开的水管（推理、实验一）'),('ch6_windows','四、派派的三扇冰窗'),('ch6_mend','五、木屑冰、补水管（实验二）'),('ch6_court','六、风口广场'),('ch6_towers','七、三座塔（日记、口令）'),('ch6_bridge','八、风暴云桥'),('ch6_sled','九、佑佑驾雪橇'),('ch6_giant','十、石巨人'),('ch6_locks','十一、双锁石门'),('ch6_water','十二、水来了、结案'),('chapter6_play','十三、整章通用'),('ch6_reason','推理本（通用字）'),('ch6_layout','石头上的字'),('ch6_tests','两个实验（面板上的字）'),('ch6_notes','实验笔记（面板上的字）'),('ch6_hud','跳段名字'),('ch6_hints','三级提示（按 H，或者卡住 40 秒；三句一组，越往后越直接）')]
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
    return N['tangtuan'] if re.match('风好大|转了',x) else None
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
