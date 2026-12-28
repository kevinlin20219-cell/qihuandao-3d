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
    for who,say,txt in(('jiaxun','鹿！','鹿！'),('jiaxun','熊！','熊！'),('jiaxun','狐狸！','狐狸！'),('jiaxun','开！','开！'),('jiashuo','哥哥！','哥哥！'),('youyou','冲呀！','冲呀！'),('oudi','呜呼！','呜呼！')):
        if who=='jiaxun' and 'rest' in which: continue
        R.setdefault(who,sp(ref(who,16000)[0],16000)); f00=1.1*f0(ref(who,24000)[0],24000); best=None
        for i in range(36):
            a,sr=gen(t,who,txt,8,.46+.05*(i%6)); a=trim(a,sr); d=len(a)/sr; h=h16(a,sr); c=cer(say,h)
            if c>0 or not .45<d<1.35: continue
            p=float(sp(np.tile(rs(a,sr),3),16000)@R[who]); f=f0(a,sr); sc=p*1.6+min(d,1.1)*.6-(abs(12*np.log2(f/f00))*.05 if f else .3)
            if best is None or sc>best[0]: best=(sc,a,sr,h,p,d,f)
        print(say,best[3],'像',round(best[4],2),round(best[5],2),'秒',round(best[6])); put(who,say,best[1],best[2],s=best[4],h=best[3])
json.dump(J,open(T+'meta.json','w'),ensure_ascii=False,indent=0)
# 4. 太短的话（一两个字）单独念容易变声：放在一句长话后面一起念，再把最后一段切下来
if 'tail' in which:
    for who,say,pre,n in(('jiaxun','我？','口令让我来喊吗。',1),('jiaxun','开！','大家都准备好了。',1),('jiaxun','结案！','水回来了，大家都很高兴。',1),('jiaxun','鹿！','看着水，听我喊。',1),('jiaxun','熊！','看着水，听我喊。',1),('jiaxun','狐狸！','看着水，听我喊。',1),('jiaxun','嗯。','让我想一想。',1),('oudi','呜呼！','雪橇滑下去啦。',1),('jiaxun','抓住弟弟！','快一点，快一点。',1)):
        R.setdefault(who,sp(ref(who,16000)[0],16000)); best=None; loud=say[-1]=='！'
        for i in range(18):
            a,sr=gen(t,who,pre+say,8,(.72,.8,.88)[i%3] if len(norm(say))<3 else .9); w=int(.01*sr); e=np.sqrt((a[:len(a)//w*w].reshape(-1,w)**2).mean(1)); th=max(.006,e.max()*.03); q=e<th; k=len(e)-1
            while k>0 and q[k]: k-=1
            z=k; run=0
            while k>0:
                run=run+1 if q[k] else 0
                if run>=11: break
                k-=1
            b=a[max(0,(k+run-3))*w:(z+8)*w]; d=len(b)/sr
            if not .16<d<1.5: continue
            h=h16(b,sr); c=cer(say,h); s=float(sp(rs(a,sr),16000)@R[who]); p=float(sp(np.tile(rs(b,sr),3),16000)@R[who]); f=f0(b,sr); sc=-c*2+s*.6+p*.8+min(d,.75)*(.8 if loud else .2)+(20*np.log10(np.sqrt((b**2).mean())/np.sqrt((a**2).mean()))*.03 if loud else 0)
            if best is None or sc>best[0]: best=(sc,b,sr,h,s,p,d,f)
        sc,b,sr,h,s,p,d,f=best; print(who,say,'听成',h,'整句像',round(s,2),'这几个字像',round(p,2),round(d,2),'秒',round(f)); put(who,say,b,sr,s=max(s,p),h=h)
    json.dump(J,open(T+'meta.json','w'),ensure_ascii=False,indent=0)
# 5. 念不准的几句：换个断句多念几遍，挑听得最准的
if 'fix' in which:
    for who,say,alts in(('jiaxun','不管它。抓紧我的手，走！',('不管它。抓紧我的手。走！','不管它。抓紧我的手，我们走！')[:1]),('tangtuan','哇！还好我重，只滑回来一格。',('哇！还好，我重。只滑回来一格。','哇！还好我重。只滑，回来一格。')),('paipai','裂口里面，还鼓着一块冰。',('裂口里面，还，鼓着一块冰。','裂口里面，还鼓着，一块冰。')),('paipai','大家都看着甲寻。',('大家都看着，甲寻。','大家，都看着甲寻。')),('jiashuo','水来了！水来了！',('水来了。水来了！','水来了！水来了！'))):
        R.setdefault(who,sp(ref(who,16000)[0],16000)); best=None
        for i in range(14):
            a,sr=gen(t,who,alts[i%len(alts)],10,.94); a=trim(a,sr); h=h16(a,sr); c=cer(say,h); s=float(sp(rs(a,sr),16000)@R[who]); sc=s-c*2
            if best is None or sc>best[0]: best=(sc,a,sr,h,s,c)
        print(who,say,'听成',best[3],round(best[4],2),round(best[5],2)); put(who,say,best[1],best[2],s=best[4],h=best[3])
    json.dump(J,open(T+'meta.json','w'),ensure_ascii=False,indent=0)
# 6. 说慢一点（用户 12-26：欧弟语速太快，甲寻也稍微快了一些）：欧弟每秒 4 个字左右，甲寻 4.8 个左右；每句念几遍，挑念得准、像本人、快慢合适的
SLOW=dict(oudi=(4.0,3.4,10,(.66,.72,.78,.84,.60)),jiaxun=(4.8,4.0,7,(.80,.86,.76,.90,.72)))
for who in [w for w in SLOW if 'slow_'+w in which]:
    CP,CS,NT,SPD=SLOW[who]; L=[l for l in json.load(open(T+'lines.json')) if l['character']==who and len(norm(l['say']))>2 and l['say'] not in('狐狸！',)]; R.setdefault(who,sp(ref(who,16000)[0],16000)); fr=f0(ref(who,24000)[0],24000)
    for l in L:
        say=l['say']; n=len(norm(say)); best=None
        for i in range(NT):
            a,sr=gen(t,who,say,8,SPD[i%5]); a=trim(a,sr); d=len(a)/sr; h=h16(a,sr); c=cer(say,h); s=float(sp(rs(a,sr),16000)@R[who]); f=f0(a,sr); cps=n/d; sc=s-c*2.5-max(0,abs(cps-(CP if n>5 else CS))-.25)*.35-(abs(np.log2(f/fr)) if f else .2)*.5
            if best is None or sc>best[0]: best=(sc,a,sr,h,s,cps,c)
            if i>=2 and best[6]==0 and best[4]>.62 and abs(best[5]-(CP if n>5 else CS))<.45: break
        print(l['id'],say,'听成',best[3],'像',round(best[4],2),'每秒',round(best[5],1),'字',flush=True); put(who,say,best[1],best[2],s=best[4],h=best[3])
    json.dump(J,open(T+'meta.json','w'),ensure_ascii=False,indent=0)
