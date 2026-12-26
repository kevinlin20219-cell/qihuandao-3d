"""甲寻站在塔前喊「鹿——！」「熊——！」「狐狸——！」。用户 12-27 00:30：鹿和熊音色不对；狐狸要连起来。
原因：一两个字单独念，合成工具会变声。和甲寻几十句话的平均音色比，旧的只有 0.16 / 0.32 / 0.26（他平常的话截半秒约 0.63）。
做法：把词放在甲寻平常的一句话里、放慢了念，用识别器的时间把词切出来，挑最像、音高自然的，再用 Praat 的原声拼接（PSOLA）把元音拉长。
试过不行的：用 WORLD 拉长或升调（音色掉到 0.15）、自己画音高线（掉到 0.25）。现在用的 0.44 / 0.58 / 0.48。
用法：python3 tts_call.py pick 鹿 420   在 420 秒里反复念，候选存进 call/raw/
      python3 tts_call.py fin           把挑好的几条拉长、收尾（下面写死了用哪几条）"""
import sys,json,hashlib,glob; sys.path.insert(0,'/home/claude/tts'); from tts_common import *; import pyworld as pw
from scipy.signal import resample_poly
O=T+'call/'; os.makedirs(O,exist_ok=True); W='jiaxun'; J=json.load(open(T+'meta.json')); r=asr(); sp=spk(); rs=lambda a:resample_poly(a,2,3).astype(np.float32); pad=np.zeros(3200,np.float32)
import parselmouth as pm; from parselmouth.praat import call   # pip install praat-parselmouth
# 甲寻的平均音色：三十句够长的话
L=[v for k,v in J.items() if k.startswith(W+'|') and v['dur']>2 and v.get('cer',1)==0][:36]; E=[]
for v in L: a,s=sf.read(T+'out/'+v['file'],dtype='float32'); E.append(sp(rs(a),16000))
C_=np.mean(E,0); C_/=np.linalg.norm(C_); base=[float(e@C_) for e in E]; OT={}
for w in('jiashuo','oudi','tangtuan','youyou'): OT[w]=sp(ref(w,16000)[0],16000)
def like(a): e=sp(np.tile(rs(a),3),16000); return float(e@C_),max(float(e@v) for v in OT.values())
F0=np.median([np.median(f[f>0]) for f in [pw.harvest(sf.read(T+'out/'+v['file'])[0],24000,f0_floor=120,f0_ceil=600)[0] for v in L[:10]]]); print('平均音色：自己的句子和它像',round(np.mean(base),2),'平常音高',round(F0))
def listen(a):
    s=r.create_stream(); s.accept_waveform(16000,np.concatenate([pad,rs(a),pad]).astype(np.float32)); r.decode_stream(s); return s.result.text,[t-.2 for t in s.result.timestamps],s.result.tokens
def env(a,sr,ms=.005): w=int(ms*sr); return np.sqrt(np.convolve(a.astype(float)**2,np.ones(w*3)/(w*3),'same')[::w]),ms
def cut(a,sr,n):
    """最后 n 个字从哪里到哪里"""
    h,ts,tk=listen(a); q=[x for x,k in zip(ts,tk) if norm(k)]
    if len(q)<n+3: return None
    e,ms=env(a,sr); t0=q[-n]; lo,hi=int(max(0,t0-.09)/ms),int((t0+.05)/ms); i=lo+int(np.argmin(e[lo:hi])) if hi>lo else int(t0/ms); end=np.where(e>e.max()*.03)[0][-1]+4; mid=None
    if n==2: lo,hi=int((q[-1]-.07)/ms),int((q[-1]+.06)/ms); mid=lo+int(np.argmin(e[lo:hi]))
    return i*ms,(mid*ms if mid else None),min(len(a)/sr,end*ms),h
def mk(x,sr,k,a,b,f0=None):
    """只拉长 a..b 这一段（占全长的比例）；f0=[(位置,赫兹)…] 时换成平滑的音高线"""
    s=pm.Sound(x.astype(float),sr); D=s.duration; m=call(s,'To Manipulation',.01,120,600); d=call('Create DurationTier','d',0,D)
    for t,v in((a*D-.01,1),(a*D+.03,k),(b*D-.02,k),(b*D+.02,1)): call(d,'Add point',max(.001,t),v)
    call([d,m],'Replace duration tier')
    if f0:
        p=call('Create PitchTier','p',0,D); [call(p,'Add point',u*D,h) for u,h in f0]; call([p,m],'Replace pitch tier')
    return call(m,'Get resynthesis (overlap-add)').values[0].astype(np.float32)
def fin(y,sr,db=0):
    n=int(.07*sr); y=y.copy(); y[-n:]*=np.linspace(1,0,n)**1.5; v=np.sort(np.abs(y))[-len(y)//50]; y=y/v*.62; return (np.tanh(y*1.3)/np.tanh(1.3)*.85).astype(np.float32)
def hnr(x,sr): h=call(pm.Sound(x.astype(float),sr),'To Harmonicity (cc)',.01,120,.1,1.); return call(h,'Get mean',0,0)
def f(x,sr): g,_=pw.harvest(x.astype(float),sr,f0_floor=110,f0_ceil=600); g=g[g>0]; return [round(q) for q in g[::max(1,len(g)//7)]]
def show(n,y,sr): print('%-16s 像%.2f/%.2f 长%.2f 听成%s 干净度%.0f 音高%s'%(n,*like(y),len(y)/sr,listen(y)[0],hnr(y,sr),f(y,sr)))
rd=lambda p: sf.read(T+p,dtype='float32')

def head(x,sr):
    """熊：从「x」的嘶声起头，前面带出来的半个字不要"""
    w=int(.01*sr); c=[]
    for i in range(0,min(len(x),int(.25*sr))-w,w): S=np.abs(np.fft.rfft(x[i:i+w]*np.hanning(w)))**2; hz=np.fft.rfftfreq(w,1/sr); c.append(S[hz>3500].sum()/(S.sum()+1e-9))
    c=np.array(c); k=int(np.argmax(c)); 
    while k>0 and c[k-1]>.35*c.max(): k-=1
    y=x[k*w:].copy(); n=int(.01*sr); y[:n]*=np.linspace(0,1,n); print('嘶声占比',np.round(c,1),'从',k*10,'毫秒起'); return y
if sys.argv[1]=='pick':
    import time; wd=sys.argv[2]; T1=float(sys.argv[3])
    M={'鹿':'头','熊':'只','狐狸':'只'}[wd]
    END=[f'你们快看，雪地里有一{M}{wd}！',f'我在山坡上看见了一{M}{wd}！',f'这座塔上画的是一{M}{wd}！',f'我看清楚了，那是一{M}{wd}！']
    MIDW=[f'大家快来看，{wd}！就在那边的雪地里！',f'你们快看，{wd}！它跑过来了！',f'我看见了，{wd}！在山坡上面！']   # 词后面有停顿，喊得自然
    def cutmid(a,sr,car):
        h,ts,tk=listen(a); q=[(x,norm(k)) for x,k in zip(ts,tk) if norm(k)]; s=''.join(k for _,k in q); tgt=norm(car)
        if len(s)!=len(tgt) or cer(car,h)>.14: return None
        k=tgt.index(norm(wd)); n=len(wd); e,ms=env(a,sr); t0=q[k][0]; t1=q[k+n][0]; lo,hi=int(max(0,t0-.10)/ms),int((t0+.05)/ms); i=lo+int(np.argmin(e[lo:hi])); j0=int((q[k+n-1][0]+.12)/ms); j1=int((t1+.02)/ms)
        if j1<=j0: return None
        j=j0+int(np.argmin(e[j0:j1])); 
        if e[j]>e.max()*.08: return None                    # 后面没停顿就不要
        mid=None
        if n==2: lo,hi=int((q[k+1][0]-.07)/ms),int((q[k+1][0]+.06)/ms); mid=(lo+int(np.argmin(e[lo:hi])))*ms
        return i*ms,mid,j*ms,h
    def trim(x,sr):
        e,ms=env(x,sr); z=np.where(e>e.max()*.04)[0]; return x[int(z[0]*ms*sr):int(min(len(x),(z[-1]+5)*ms*sr))],z[0]*ms
    t=tts(1); R_=[]; t_=time.time(); i=0; out=O+'raw/'; os.makedirs(out,exist_ok=True)
    while time.time()-t_<T1:
        m=i%2; car=(MIDW[(i//2)%3] if m else END[(i//2)%4]); spd=(.62,.70,.78,.86,.55)[(i//3)%5]; i+=1; a,sr=gen(t,W,car,10,spd)
        try: c=cutmid(a,sr,car) if m else cut(a,sr,len(wd))
        except Exception: c=None
        if not c or (not m and cer(car,c[3])>.12): continue
        p,mid,q,h=c; x,off=trim(a[int(p*sr):int(q*sr)].copy(),sr); d=len(x)/sr
        if not .34<=d<=1.05: continue
        n=int(.008*sr); x[:n]*=np.linspace(0,1,n); n=int(.05*sr); x[-n:]*=np.linspace(1,0,n)
        ff,_=pw.harvest(x.astype(float),sr,f0_floor=110,f0_ceil=600); f=ff[ff>0]
        if len(f)<20: continue
        me,ot=like(x); hh=listen(x)[0]; e,ms=env(x,sr); g=0.; dip=0.; jump=float(np.abs(np.diff(np.log2(f))).max()*12)
        if len(wd)==2:
            k=int((mid-p-off)/ms); k=min(max(k,10),len(e)-10); a0,b0=e[:k].max(),e[k:].max(); g=float(20*np.log10(e[max(1,k-16):k+16].min()/min(a0,b0))); dip=float((ff[max(0,k-16):k+16]==0).mean())
        whole=float(sp(rs(a),16000)@C_); b=(f[-len(f)//3:].mean()/f[:max(1,len(f)//3)].mean())
        R_.append((me+.25*whole+.1*min(d,.7)-.4*max(0,ot-.3)-(.12 if cer(wd,hh) else 0)-(.1 if jump>5 else 0)+(g/90 if len(wd)==2 else 0)-dip*.3,'%s %s 听成%s 整句%.2f 像%.2f/%.2f 长%.2f 音高%d 前%d后%d 跳%.0f 中间%.0fdB断%.0f%%'%('句中' if m else '句尾',spd,hh,whole,me,ot,d,np.median(f),f[:len(f)//3].mean(),f[-len(f)//3:].mean(),jump,g,dip*100),x,sr,a))
    R_.sort(key=lambda x:-x[0]); print(wd,'试了',i,'条，能用',len(R_))
    for j,x in enumerate(R_[:9]): print(wd,j,'%.2f'%x[0],x[1]); sf.write(f'{out}{wd}{j}.wav',x[2],x[3]); sf.write(f'{out}{wd}{j}_w.wav',x[4],x[3])
if sys.argv[1]=='fin':
    for n in(1,0):
        x,sr=rd(f'call/raw1/熊{n}.wav'); x=head(x,sr); show(f'熊{n} 切头',x,sr)
        for k in(1.7,2.0): y=fin(mk(x,sr,k,.4,.82),sr); show(f'熊{n} 拉{k}',y,sr); sf.write(f'{O}F熊{n}_{k}.wav',y,sr)
    x,sr=rd('call/raw/鹿0.wav')
    for k in(1.8,2.0): y=fin(mk(x,sr,k,.3,.72),sr); show(f'鹿 拉{k}',y,sr); sf.write(f'{O}F鹿_{k}.wav',y,sr)
    x,sr=rd('call/keep/狐狸a4.wav')
    for a,b,k in((.6,.9,2.2),(.55,.88,2.4),(.12,.9,1.5)): y=fin(mk(x,sr,k,a,b),sr); e,_=env(y,sr); m=len(e); show(f'狐狸 {a}-{b} {k}',y,sr); print('   响度',[round(20*np.log10(v/e.max()+1e-4)) for v in e[::5]]); sf.write(f'{O}F狐狸_{a}_{k}.wav',y,sr)
