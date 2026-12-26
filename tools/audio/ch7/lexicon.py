"""给合成工具的词典补读音：多音字、「一」「不」的变调。用法：python3 lexicon.py <原词典> <lines.json> <输出词典>
合成工具按最长的词查词典，所以把整个短语连同正确的读音加进去就行，不用再拿同音字代替。"""
import sys,re,json
O,LJ,W=sys.argv[1:4]
FIX="""数到 sh0 u3 d0 ao4
数一数 sh0 u3 y0 i1 sh0 u3
数三二一 sh0 u3 s0 an1 er4 y0 i1
听我数 t0 ing1 w0 o3 sh0 u3
够得着 g0 ou4 d0 e5 zh0 ao2
得让汤团 d0 ei3 r0 ang4 t0 ang1 t0 uan2
睡着了 sh0 ui4 zh0 ao2 l0 e5
等着 d0 eng3 zh0 e5
顶着 d0 ing3 zh0 e5
提着 t0 i2 zh0 e5
拉着 l0 a1 zh0 e5
抓着 zh0 ua1 zh0 e5
刻着 k0 e4 zh0 e5
画着 h0 ua4 zh0 e5
藏着 c0 ang2 zh0 e5
会转 h0 ui4 zh0 uan4
乱转 l0 uan4 zh0 uan4
转到 zh0 uan4 d0 ao4
转盘 zh0 uan4 p0 an2
转好 zh0 uan4 h0 ao3
要长 y0 ao4 ch0 ang2
最长 z0 ui4 ch0 ang2
又长了 y0 ou4 zh0 ang3 l0 e5
长出来 zh0 ang3 ch0 u1 l0 ai2
长在 zh0 ang3 z0 ai4
还给你 h0 uan2 g0 ei3 n0 i3
手要空出来 sh0 ou3 y0 ao4 k0 ong4 ch0 u1 l0 ai2
往回歪 w0 ang3 h0 ui2 w0 ai1
葛藤 g0 e2 t0 eng2
都倒一次 d0 ou1 d0 ao4 y0 i2 c0 i4
好重 h0 ao3 zh0 ong4
太重 t0 ai4 zh0 ong4
行吗 x0 ing2 m0 a5
鼓槌 g0 u3 ch0 ui2
掌机 zh0 ang3 j0 i1
乱晃 l0 uan4 h0 uang4
木盘 m0 u4 p0 an2
弹呢 t0 an2 n0 e5
看台 k0 an4 t0 ai2
一捧土 y0 i4 p0 eng3 t0 u3"""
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
