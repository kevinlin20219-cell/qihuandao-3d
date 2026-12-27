"""给合成工具的词典补读音：多音字、「一」「不」的变调。用法：python3 lexicon.py <原词典> <lines.json> <输出词典>
合成工具按最长的词查词典，所以把整个短语连同正确的读音加进去就行，不用再拿同音字代替。"""
import sys,re,json
O,LJ,W=sys.argv[1:4]
FIX="""数到 sh0 u3 d0 ao4
再数还剩 z0 ai4 sh0 u3 h0 ai2 sh0 eng4
得退回去 d0 ei3 t0 ui4 h0 ui2 q0 u4
得过桥 d0 ei3 g0 uo4 q0 iao2
得慢慢 d0 ei3 m0 an4 m0 an4
得先扶 d0 ei3 x0 ian1 f0 u2
得快回去 d0 ei3 k0 uai4 h0 ui2 q0 u4
够得着 g0 ou4 d0 e5 zh0 ao2
留一点空 l0 iu2 y0 i4 d0 ian3 k0 ong4
藏着 c0 ang2 zh0 e5
还不够 h0 ai2 b0 u2 g0 ou4
转几个 zh0 uan4 j0 i3 g0 e4
也不转 y0 e3 b0 u2 zh0 uan4
也没转 y0 e3 m0 ei2 zh0 uan4
都在转 d0 ou1 z0 ai4 zh0 uan4
转不动 zh0 uan4 b0 u2 d0 ong4
转了一个 zh0 uan4 l0 e5 y0 i2 g0 e4
转了两个 zh0 uan4 l0 e5 l0 iang3 g0 e4
长桌 ch0 ang2 zh0 uo1
咕噜地 g0 u1 l0 u1 d0 e5
不转 b0 u2 zh0 uan4
线索 x0 ian4 s0 uo3
还差 h0 ai2 ch0 a4
还缺 h0 ai2 q0 ue1
倒过来 d0 ao4 g0 uo4 l0 ai2
倒挂着 d0 ao4 g0 ua4 zh0 e5
转半圈 zh0 uan4 b0 an4 q0 uan1
转得最快 zh0 uan4 d0 e5 z0 ui4 k0 uai4
坐得下 z0 uo4 d0 e5 x0 ia4
翻了个跟头 f0 an1 l0 e5 g0 e4 g0 en1 t0 ou5
朝下 ch0 ao2 x0 ia4
空的 k0 ong1 d0 e5"""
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
