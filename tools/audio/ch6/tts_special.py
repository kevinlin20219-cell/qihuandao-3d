"""三类单独做的声音：
1. 甲溯的口头禅「哼，你们太坏了！」：要强调「太坏了」，撒娇，不是真生气。多念几十遍，挑「太坏了」比前面更高、更响、更长的那一遍。
2. 甲寻数「三、二、一」：一口气念完再切开，三个字的语气才连得上。
3. 喊出去的：「鹿——！」「熊——！」「狐狸——！」「开——！」：慢速念，挑喊得最长、最响亮的。"""
import sys,json,hashlib; sys.path.insert(0,'/home/claude/tts'); from tts_common import *; from scipy.signal import resample_poly
s0=open('/home/claude/qihuandao-3d/tools/audio/ch3/tts_shout.py').read(); exec(s0[s0.index('def segs'):s0.index('def out')])
s1=open('/home/claude/tts/tts_batch.py').read(); exec(s1[s1.index('def rs'):s1.index('want=')]); exec(s1[s1.index('def f0'):s1.index('RF=')])
t=tts(2); r=asr(); sp=spk(); R={w:sp(ref(w,16000)[0],16000) for w in('jiaxun','jiashuo')}; J=json.load(open(T+'meta.json')); pad=np.zeros(4000,np.float32)
def put(who,say,a,sr,**k): f=hashlib.md5((who+'|'+say).encode()).hexdigest()[:12]+'.wav'; sf.write(T+'out/'+f,a,sr); J[who+'|'+say]=dict(file=f,cer=0,dur=round(len(a)/sr,2),heard=k.get('h',''),tries=1,cps=3,sim=round(k.get('s',0),3))
def h16(a,sr): return hear(r,np.concatenate([pad,rs(a,sr),pad]),16000)
which=sys.argv[1:] or ['bad','count','shout']
if 'bad' in which:
    best=[]
    for i,(txt,v) in enumerate([(a,b) for a in('哼！你们，太坏了！','哼！你们太坏了！','哼，你们太坏了！') for b in(.78,.86,.94) for _ in range(6)]):
        a,sr=gen(t,'jiashuo',txt,8,v); a=trim(a,sr); h=h16(a,sr); c=cer('你们太坏了',h.replace('哼','')); 
        if c>0: continue
        s=float(sp(rs(a,sr),16000)@R['jiashuo']); n=len(a); tail=a[int(n*.52):]; head=a[int(n*.22):int(n*.5)]; f1,f2=f0(tail,sr),f0(head,sr); e=lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-6)
        if not f1 or not f2: continue
        up=12*np.log2(f1/f2); loud=e(tail)-e(head); d=n/sr; sc=min(up,6)*.12+min(loud,6)*.1+s*1.2-(abs(d-1.9)*.4); best.append((sc,i,txt,v,round(up,1),round(loud,1),round(s,2),round(d,2),a,sr,h))
    best.sort(key=lambda x:-x[0]); [print(b[:8]) for b in best[:5]]; b=best[0]; put('jiashuo','哼，你们太坏了！',b[8],b[9],s=b[6],h=b[10])
if 'count' in which:
    best=None
    for i in range(18):
        a,sr=gen(t,'jiaxun','三。二。一！',8,.8); S,w=segs(a,sr)
        if len(S)!=3: continue
        P=[a[max(0,s-2)*w:(z+6)*w] for s,z in S]; h=[h16(p,sr) for p in P]; ok=sum(cer(x,y)==0 for x,y in zip('三二一',h)); s=float(sp(rs(a,sr),16000)@R['jiaxun']); sc=ok+s
        if best is None or sc>best[0]: best=(sc,P,h,s,sr)
    print(best[2],round(best[3],2)); [put('jiaxun',c+'。',p,best[4],s=best[3],h=h) for c,p,h in zip('三二一',best[1],best[2])]
if 'shout' in which:
    for say in('鹿！','熊！','狐狸！','开！'):
        best=None
        for i in range(16):
            a,sr=gen(t,'jiaxun',say,8,.5+.06*(i%4)); a=trim(a,sr); h=h16(a,sr); c=cer(say,h); s=float(sp(rs(a,sr),16000)@R['jiaxun']); d=len(a)/sr; f=f0(a,sr); sc=-c*2+s+min(d,.95 if len(say)<3 else 1.2)*.9-(max(0,d-1.3))*2+(.2 if 200<f<420 else 0)
            if best is None or sc>best[0]: best=(sc,a,sr,h,s,d,f)
        print(say,best[3],round(best[4],2),round(best[5],2),round(best[6])); put('jiaxun',say,best[1],best[2],s=best[4],h=best[3])
json.dump(J,open(T+'meta.json','w'),ensure_ascii=False,indent=0)
