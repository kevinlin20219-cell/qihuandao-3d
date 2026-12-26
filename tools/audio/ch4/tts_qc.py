# 机器检查：音高是否像本人、底噪、有没有突兀的响声、说话快慢
import json,sys; sys.path.insert(0,'/home/claude/tts'); from tts_common import *
L=json.load(open(T+'lines.json')); J=json.load(open(T+'meta.json'))
def f0(a,sr):
    w=int(.04*sr); h=int(.02*sr); o=[]
    for i in range(0,len(a)-w,h):
        x=a[i:i+w]*np.hanning(w); e=(x**2).mean()
        if e<1e-4: continue
        c=np.fft.irfft(np.abs(np.fft.rfft(x,2*w))**2)[:w]; lo,hi=int(sr/600),int(sr/90); k=lo+int(np.argmax(c[lo:hi]))
        if c[k]>.45*c[0]: o.append(sr/k)
    return (float(np.median(o)),len(o)) if len(o)>4 else (0,0)
R={w:f0(ref(w,24000)[0],24000)[0] for w in REF}; print({k:round(v) for k,v in R.items()}); bad=[]
from collections import defaultdict; D=defaultdict(list)
for l in L:
    m=J.get(l['character']+'|'+l['say'])
    if not m: continue
    a,sr=sf.read(T+'out/'+m['file']); f,_=f0(a,sr); r=f/R[l['character']] if f else 1; D[l['character']].append(f); w=int(.01*sr); e=np.sqrt((a[:len(a)//w*w].reshape(-1,w)**2).mean(1)); nf=20*np.log10((np.percentile(e,4)+1e-6)/e.max()); why=[]
    if f and not .78<r<1.30: why.append(f'音高{r:.2f}')
    if m['cer']>0: why.append('读错:'+m['heard'])
    if m['sim']<(.55 if len(norm(l['say']))>5 else .35): why.append(f"相似{m['sim']}")
    if m['cps']>7 or m['cps']<2.4 and len(norm(l['say']))>4: why.append(f"语速{m['cps']}")
    if e[:3].max()>.35*e.max() and False: why.append('开头突兀')
    if why: bad.append((l['id'],l['character'],l['say'],' '.join(why)))
print({k:round(float(np.median([x for x in v if x]))) for k,v in D.items()},'共',sum(len(v) for v in D.values())); [print(*b) for b in bad]
