"""专挑声调：「紧」要念成第三声（低），不能念成「近、进」（高往下掉）。识别要听成「紧」，音高也要低。
用法：python3 tone_pick.py measure（量现在的） | make 次数 [句子编号…]（重念并挑）"""
import sys,json,os,time; sys.path.insert(0,'/home/claude/tts'); from tts_common import *
import librosa
from scipy.signal import resample_poly
V='/home/claude/qihuandao-3d/site/voice/voice_ch7_v001/'; D=json.load(open(V+'voice_index.json')); R=asr()
def f0(a,sr): return librosa.pyin(a.astype(np.float64),fmin=90,fmax=650,sr=sr,frame_length=1024,hop_length=240)[0]
BASE={w:float(np.nanmedian(f0(ref(w)[0],24000))) for w in REF}
r16=lambda a: resample_poly(a,2,3).astype(np.float32)
def look(a,who):
    s=R.create_stream(); s.accept_waveform(16000,r16(a)); R.decode_stream(s); tk,ts=list(s.result.tokens),list(s.result.timestamps); st=12*np.log2(f0(a,24000)/BASE[who]); o=[]
    for i,(c,t0) in enumerate(zip(tk,ts)):
        if c in '紧近进今尽劲仅禁金':
            t1=ts[i+1] if i+1<len(ts) else min(len(a)/24000,t0+.35); x=st[int(t0*100)+3:max(int(t1*100),int(t0*100)+6)]; x=x[~np.isnan(x)]
            y=st[int(t1*100)+2:int(t1*100)+14]; y=y[~np.isnan(y)]; o.append(dict(字=c,头=round(float(np.median(x[:3])),1) if len(x) else None,低=round(float(np.percentile(x,25)),1) if len(x) else None,后=round(float(np.median(y)),1) if len(y) else None))
    return s.result.text,o
J={k:l for k,l in D['lines'].items() if '紧' in k}
if __name__=='__main__' and sys.argv[1]=='measure':
    for k,l in J.items():
        open('/tmp/x.mp3','wb').write(open(V+D['packs'][l[0]],'rb').read()[l[1]:l[1]+l[2]]); a=rd('/tmp/x.mp3',24000); print(l[4],k,'|',*look(a,k.split('|')[0]))
if __name__=='__main__' and sys.argv[1]=='make':
    from scipy.signal import resample_poly
    src=open('/home/claude/qihuandao-3d/tools/audio/ch7/tts_batch.py').read(); i=src.index('def trim('); j=src.index('want=lambda'); exec(src[i:j])
    L={l['id']:l for l in json.load(open(T+'lines.json'))}; N=int(sys.argv[2]); t=tts(1); sp=spk(); OUT='/tmp/jin/'; SPEED=dict(oudi=.80,beibei=.94); lim=time.time()+float(os.environ.get('LIM','540'))
    PF=OUT+'best.json' if len(sys.argv)<4 else OUT+'best_'+sys.argv[3]+os.environ.get('SPD','')+'.json'; B=json.load(open(PF)) if os.path.exists(PF) else {}
    ids=sys.argv[3:]; R16={}
    for q in range(N):
        for id in ids:
            if time.time()>lim: sys.exit(print('时间到，第',q,'遍'))
            l=L[id]; w=l['character']; say=l['say']; n=len(norm(say)); T3=B.setdefault(id,[])
            if len(T3)>=3 and T3[2][0]<-.45: continue
            if w not in R16: R16[w]=sp(ref(w,16000)[0],16000)
            a,sr=gen(t,w,say,8,(.90 if n<=6 else .97)*float(os.environ.get('SPD','1'))*SPEED.get(w,1.)); a=trim(a,sr); h,o=look(a,w); c=cer(say,h); s=float(sp(r16(a),16000)@R16[w]); cps=n/(len(a)/sr)
            if len(o)!=1 or o[0]['头'] is None: continue
            x=o[0]; bk=x['后'] if x['后'] is not None else x['低']-2; pd=abs(np.log(np.nanmedian(f0(a,sr))/BASE[w])); k=c*4+(x['字']!='紧')*1.5+max(0,x['头']+.5)*.35+max(0,x['低']+3)*.3+max(0,x['低']-bk-1)*.12-s+max(0,pd-.12)*2+(cps>6.4)*.5+(cps<2)*.5
            f=f'{OUT}{id}_{int(time.time()*1000)%10**9}.wav'; T3.append([round(k,2),f,h,x,round(s,2),round(cps,1)]); T3.sort(key=lambda z:z[0]); sf.write(f,a,sr)
            for z in T3[3:]: os.remove(z[1])
            del T3[3:]; json.dump(B,open(PF,'w'),ensure_ascii=False,indent=0)
    print('做完')
