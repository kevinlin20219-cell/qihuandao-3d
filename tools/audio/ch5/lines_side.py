"""第五章支线要配音的台词：python3 lines_side.py <src/level/ch5_side.ts> <输出 lines_side.json>。从源码里抽「谁说什么」，「当时操作的人」说的话按可能的说话人每人录一遍。
漏了会在 tests/ch5_side_test.py 最后一行「漏配」里列出来。"""
import re,json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from lines import spoken,key,SAY
B,H,O,P='beibei hanhan oudi paipai'.split()
SAY.update({'按 Q 吹一吹，看石头答不答应。':'吹一吹，看石头答不答应。','换涵涵，走到大树前的鼓旁按 E。':'换涵涵，走到大树前面的鼓旁边。','换派派，走到圆木片上按 E。':'换派派，走到圆木片上。','走到空地中间的沙圈，按 E。':'走到空地中间的沙圈旁边。',
 '叮！最小的，声音最高。':'叮！最小的，声音最高。','停！':'停！','好，走！':'好，走！','吱——！Cool！叶子也会唱歌！':'吱！Cool！叶子也会唱歌！','咚——好低呀！它是最大的一块。':'咚！好低！它是最大的一块。'})
WHO={'换涵涵来敲，妈妈才爱跳。':[B,O,P],'派派的眼睛最尖，让她来看。':[B,H,O],'我的脚步太响了，让北北来。':[H,O,P],'嘘……小兽动耳朵了，轻一点。':[P,B],'我再走慢一点……':[B],'妈妈守着窝。先请涵涵敲鼓。':[B],'先让派派站上圆木片放哨。':[B],'它看见我了。再来一次。':[B]}
s=open(sys.argv[1]).read(); o=[]; seen=set()
def add(w,t):
    k=w+'|'+key(t)
    if t.startswith('（') or k in seen: return
    seen.add(k); o.append(dict(id=f'ch5s_{len(o)+1:03d}',character=w,text=t,say=spoken(t)))
for m in re.finditer(r"'(beibei|hanhan|oudi|paipai)'(?: as CharId)?, '([^']*[\u4e00-\u9fff][^']*)'",s): add(m[1],m[2])
for t,W in WHO.items(): assert t in s,t; [add(w,t) for w in W]
m=re.search(r"\(\(\[([^\]]+)\] as CharId\[\]\)\[n - 1\], \[([^\]]+)\]",s); [add(w,t) for w,t in zip(re.findall(r"'(\w+)'",m[1]),re.findall(r"'([^']+)'",m[2]))]
o=[l for l in o if l['text'] not in ('涵涵敲鼓','派派放哨','北北悄悄走过去')]
json.dump(o,open(sys.argv[2],'w'),ensure_ascii=False,indent=0); print(len(o),'句',sum(len(l['say']) for l in o),'字')
if len(sys.argv)>3: [print(l['character'],l['text'],'' if l['say']==l['text'] else '→ '+l['say']) for l in o]
