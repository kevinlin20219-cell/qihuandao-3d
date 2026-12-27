"""第七章几类单独做的声音（在 tts_batch.py 之后跑）：
1. 甲溯的口头禅「哼，你们太坏了！」、甲寻喊「三、二、一」：直接用第六章做好、用户听过的那几条（都是合成的）。
2. 佑佑数「一」到「八」、涵涵喊「三、二、一」：一口气念完再切开，语气才连得上。
3. 太短的话：放在一句话后面一起念，再把最后一段切下来。
用法：python3 tts_special.py <第六章配音目录 site/voice/voice_ch6_v001> [ch6] [count] [tail]"""
import sys,json,hashlib,os; sys.path.insert(0,'/home/claude/tts'); from tts_common import *
C3='/home/claude/qihuandao-3d/tools/audio/ch3/tts_shout.py'; s0=open(C3).read(); exec(s0[s0.index('def segs'):s0.index('def out')])
s1=open(T+'tts_batch.py').read(); exec(s1[s1.index('def rs'):s1.index('want=')]); exec(s1[s1.index('def f0'):s1.index('RF=')])
V6=sys.argv[1]; which=sys.argv[2:] or ['ch6','count','tail']; r=asr(); sp=spk(); R={}; RF={}; J=json.load(open(T+'meta.json')); pad=np.zeros(4000,np.float32); t=tts(2)
def who_(w):
    if w not in R: R[w]=sp(ref(w,16000)[0],16000); RF[w]=f0(ref(w,24000)[0],24000)
    return R[w]
def put(who,say,a,sr,**k): f=hashlib.md5((who+'|'+say).encode()).hexdigest()[:12]+'.wav'; sf.write(T+'out/'+f,a,sr); J[who+'|'+say]=dict(file=f,cer=0,dur=round(len(a)/sr,2),heard=k.get('h',''),tries=1,cps=3,sim=round(k.get('s',0),3))
h16=lambda a,sr: hear(r,np.concatenate([pad,rs(a,sr),pad]),16000)
def save(): json.dump(J,open(T+'meta.json','w'),ensure_ascii=False,indent=0)
if 'ch6' in which:
    j=json.load(open(V6+'/voice_index.json'))
    for k,who,say in(('jiashuo|哼你们太坏了','jiashuo','哼，你们太坏了！'),('jiaxun|三','jiaxun','三！'),('jiaxun|二','jiaxun','二！'),('jiaxun|一','jiaxun','一！')):
        v=j['lines'][k]; open('/tmp/_6.mp3','wb').write(open(os.path.join(V6,j['packs'][v[0]]),'rb').read()[v[1]:v[1]+v[2]]); a=rd('/tmp/_6.mp3',24000); put(who,say,a,24000,s=.9,h='第六章'); print(say,round(len(a)/24000,2),'秒'); save()
if 'count' in which:
    for who,txt,says,v in(('youyou','一！二！三！四！',['一。','二。','三。','四。'],.76),('youyou','五！六！七！八！',['五。','六。','七。','八！'],.76),('hanhan','三！二！一！',['三！','二！','一！'],.72)):
        best=None; who_(who)
        for i in range(16):
            a,sr=gen(t,who,txt,8,v+.04*(i%3)); S,w=segs(a,sr)
            if len(S)!=len(says): continue
            P=[a[max(0,s-2)*w:(z+6)*w] for s,z in S]; h=[h16(p,sr) for p in P]; ok=sum(cer(x,y)==0 for x,y in zip(says,h)); s=float(sp(rs(a,sr),16000)@R[who]); sc=ok+s
            if best is None or sc>best[0]: best=(sc,P,h,s,sr)
        if not best: print(who,'没切出来'); continue
        print(who,best[2],round(best[3],2),flush=True); [put(who,c,p,best[4],s=best[3],h=h) for c,p,h in zip(says,best[1],best[2])]; save()
if 'tail' in which:
    for who,say,pre in(('tangtuan','我来拉！嘿！','你们都让开一点。'),('oudi','呀吼！','我从树根上滑下去啦。'),('youyou','好了！','大家都准备好了吗。'),('oudi','好了好了！','大家都准备好了吗。'),('tangtuan','我们来啦！','桥那边有人在喊。'),('jiaxun','你怎么飘起来了！','弟弟，快抓住我的手。'),('youyou','四。','我来数一数，一，二，三。'),('youyou','五。','我来数一数，三，四。'),('beibei','一下。','我来数一数。'),('beibei','两下。','我来数一数。'),('hanhan','我来了。','派派，别怕。')):
        who_(who); best=None; loud=say[-1]=='！'
        for i in range(9):
            a,sr=gen(t,who,pre+say,8,(.80,.86,.92)[i%3]*(.84 if who=='oudi' else 1)); w=int(.01*sr); e=np.sqrt((a[:len(a)//w*w].reshape(-1,w)**2).mean(1)); th=max(.006,e.max()*.03); q=e<th; k=len(e)-1
            while k>0 and q[k]: k-=1
            z=k; run=0; gap=11 if len(norm(say))<4 or '！' not in say[:-1] and '，' not in say else 26
            while k>0:
                run=run+1 if q[k] else 0
                if run>=gap: break
                k-=1
            b=a[max(0,(k+run-3))*w:(z+8)*w]; d=len(b)/sr
            if not .16<d<2.4: continue
            h=h16(b,sr); c=cer(say,h); s=float(sp(rs(a,sr),16000)@R[who]); p=float(sp(np.tile(rs(b,sr),3),16000)@R[who]); sc=-c*2+s*.6+p*.8+min(d,.75)*(.6 if loud else .2)
            if best is None or sc>best[0]: best=(sc,b,sr,h,s,p,d,c)
        if not best: print(who,say,'没切出来'); continue
        sc,b,sr,h,s,p,d,c=best; print(who,say,'听成',h,'整句像',round(s,2),'这几个字像',round(p,2),round(d,2),'秒',flush=True)
        if c<=J.get(who+'|'+say,{'cer':1})['cer']: put(who,say,b,sr,s=max(s,p),h=h); J[who+'|'+say]['cer']=round(c,3); save()
save()
