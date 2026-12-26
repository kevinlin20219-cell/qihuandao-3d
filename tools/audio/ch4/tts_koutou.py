"""甲溯的口头禅「哼，你们太坏了！」（用户 12-26 18:21 定、18:38 加「哼」）：整句分两截合成，前一截慢、响、音调起伏大，后一截轻一点，再接起来；涵涵那句照常。
用法：python3 tts_koutou.py → /home/claude/koutou/jiashuo.wav、hanhan.wav；再用 add_lines.py 接到配音包末尾。"""
import sys,json; sys.path.insert(0,'/home/claude/tts'); from tts_common import *
from scipy.signal import resample_poly
L=json.load(open(T+'lines.json')); print([ (l.get('text'),l['say']) for l in L if '甲溯' in str(l.get('text',''))][:2])
nm=next((l['say'] for l in L if str(l.get('text','')).startswith('甲溯，')),'甲溯，')[:2]
t=tts(2); r=asr(); sp=spk(); O='/home/claude/koutou/'
rs=lambda a:resample_poly(a,2,3).astype(np.float32)
def trim(a,sr):
    w=int(.01*sr); n=len(a)//w; e=np.sqrt((a[:n*w].reshape(n,w)**2).mean(1)); k=np.where(e>max(.004,e.max()*.02))[0]; return a[max(0,k[0]-2)*w:min(n,k[-1]+7)*w]
def f0(a,sr):
    w=int(.04*sr); h=int(.02*sr); o=[]
    for i in range(0,len(a)-w,h):
        x=a[i:i+w]*np.hanning(w)
        if (x**2).mean()<1e-4: continue
        c=np.fft.irfft(np.abs(np.fft.rfft(x,2*w))**2)[:w]; lo,hi=int(sr/600),int(sr/110); k=lo+int(np.argmax(c[lo:hi]))
        if c[k]>.45*c[0]: o.append(sr/k)
    return np.array(o) if len(o)>3 else np.array([0.])
def pick(who,text,sps,n,score):
    R=sp(ref(who,16000)[0],16000); C=[]
    for i in range(n):
        s=sps[i%len(sps)]; a,sr=gen(t,who,text,8,s); a=trim(a,sr); p=np.concatenate([np.zeros(3000,np.float32),rs(a),np.zeros(3000,np.float32)]); h=hear(r,p,16000); c=cer(text,h); sm=float(sp(rs(a),16000)@R); q=f0(a,sr); C.append((c,score(sm,q,len(a)/sr),a,sr,h,sm,q,s))
    ok=[x for x in C if x[0]==0] or sorted(C,key=lambda x:x[0])[:2]; b=max(ok,key=lambda x:x[1]); print(who,text,'可用',len(ok),'/',n,'听成',b[4],'音色',round(b[5],2),'音高',round(float(np.median(b[6]))),'-',round(float(np.percentile(b[6],95))),'时长',round(len(b[2])/b[3],2),'语速',b[7],flush=True); return b[2],b[3]
rng=lambda q:np.percentile(q,95)-np.percentile(q,10)
A,sr=pick('jiashuo','哼，你们太坏了！',[.78,.84,.90],36,lambda s,q,d:min(s,.7)*3+rng(q)/90+np.percentile(q,95)/260+(-1 if d<1.4 or d>2.7 else 0))
B,_=pick('jiashuo','又欺负我！',[.88,.95],14,lambda s,q,d:min(s,.7)*3+rng(q)/140+(-1 if d<.6 or d>1.5 else 0))
C,_=pick('hanhan',nm+'，你是最棒的！',[.92,1.0],14,lambda s,q,d:min(s,.75)*3+rng(q)/160+(-1 if d>2.6 else 0))
rms=lambda x:np.sqrt((x[np.abs(x)>.01]**2).mean())
def lvl(x,db): x=x*(10**(db/20)/rms(x)); m=np.abs(x).max(); return np.tanh(x/.9)*.9 if m>.9 else x
g=lambda s:np.zeros(int(s*sr),np.float32)
A,B,C=lvl(A,-15.5),lvl(B,-19.5),lvl(C,-18.5); J=np.concatenate([A,g(.24),B]); sf.write(O+'jiashuo.wav',J,sr); sf.write(O+'hanhan.wav',C,sr); sf.write(O+'all.wav',np.concatenate([g(.15),J,g(.55),C,g(.3)]),sr)
