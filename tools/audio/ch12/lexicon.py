"""给合成工具的词典补读音：多音字、「一」「不」的变调。用法：python3 lexicon.py <原词典> <lines.json> <输出词典>
合成工具按最长的词查词典，所以把整个短语连同正确的读音加进去就行，不用再拿同音字代替。"""
import sys,re,json
O,LJ,W=sys.argv[1:4]
FIX="""转不转 zh0 uan4 b0 u2 zh0 uan4
转起来 zh0 uan4 q0 i3 l0 ai2
转不动 zh0 uan4 b0 u2 d0 ong4
转得动 zh0 uan4 d0 e5 d0 ong4
转一转 zh0 uan3 y0 i4 zh0 uan3
转到箭头 zh0 uan3 d0 ao4 j0 ian4 t0 ou2
空空的 k0 ong1 k0 ong1 d0 e5
空了 k0 ong1 l0 e5
空着 k0 ong1 zh0 e5
空的 k0 ong1 d0 e5
够不着 g0 ou4 b0 u4 zh0 ao2
倒着走 d0 ao4 zh0 e5 z0 ou3
倒木 d0 ao3 m0 u4
还给它 h0 uan2 g0 ei3 t0 a1
还卡着 h0 ai2 q0 ia3 zh0 e5
还差 h0 ai2 ch0 a4
还缺 h0 ai2 q0 ue1
得先 d0 ei3 x0 ian1
得一根一根 d0 ei3 y0 i4 g0 en1 y0 i4 g0 en1
得斜着放 d0 ei3 x0 ie2 zh0 e5 f0 ang4
得汤团 d0 ei3 t0 ang1 t0 uan2
得涵涵 d0 ei3 h0 an2 h0 an2
得佑佑 d0 ei3 y0 ou4 y0 ou4
种着花 zh0 ong4 zh0 e5 h0 ua1
好重 h0 ao3 zh0 ong4
嘘 x0 u1
只剩 zh0 i3 sh0 eng4
只晃 zh0 i3 h0 uang4
只照得见 zh0 i3 zh0 ao4 d0 e5 j0 ian4
数到一 sh0 u3 d0 ao4 y0 i1
一起数 y0 i4 q0 i3 sh0 u3
开始数 k0 ai1 sh0 i3 sh0 u3"""
D={}; src=open(O,encoding='utf-8').read()
for l in src.split('\n'):
    p=l.split()
    if p: D.setdefault(p[0],p[1:])
X={l.split()[0]:l.split()[1:] for l in FIX.split('\n')}; D.update(X); M=10
def seg(t):
    i=0; o=[]
    while i<len(t):
        for n in range(min(M,len(t)-i),0,-1):
            if t[i:i+n] in D: o.append(t[i:i+n]); i+=n; break
        else: o.append(''); i+=1
    return o
add={}
for l in json.load(open(LJ)):
    s=seg(l['say'])
    # 动词后面的「得」念轻声
    for a,b in zip(s,s[1:]+['']):
        if b=='得' and a and re.match('[一-鿿]',a) and D['得'][-1]!='e5': add[a[-1]+'得' if len(a)==1 else a+'得']=D[a]+['d0','e5']
        if a in('一','不') and b and re.match('[一-鿿]',b):
            t=[x for x in D[b] if not x.endswith('0')][0][-1]; pre=l['say'][max(0,l['say'].find(a+b)-1):][:1] if l['say'].find(a+b)>0 else ''
            if a=='一' and pre not in('第','到') : add['一'+b]=['y0','i2' if t=='4' else 'i4']+D[b] if t in'1234' else D['一']+D[b]
            if a=='不' and t=='4': add['不'+b]=['b0','u2']+D[b]
X.update({k:v for k,v in add.items() if k not in D}); open(W,'w',encoding='utf-8').write(src.rstrip('\n')+'\n'+'\n'.join(k+' '+' '.join(v) for k,v in X.items())+'\n'); print(len(X),'条：',' '.join(k+'('+''.join(x.replace('0','')+(' ' if x[-1]!='0' else '') for x in v).strip()+')' for k,v in X.items()))
