import sys; sys.path.insert(0,'/home/claude/tts'); from tts_common import *
from scipy.signal import resample_poly
t=tts(2); r=asr(); sp=spk(); O=T+'shout/'; os.makedirs(O,exist_ok=True)
def segs(a,sr):
    w=int(.01*sr); n=len(a)//w; e=np.sqrt((a[:n*w].reshape(n,w)**2).mean(1)); on=e>max(.006,e.max()*.05); out=[]; s=None; gap=0
    for i in range(n):
        if on[i]:
            if s is None: s=i
            gap=0; z=i
        elif s is not None:
            gap+=1
            if gap>7: out.append((s,z)); s=None
    if s is not None: out.append((s,z))
    return [(s,z) for s,z in out if z-s>=6],w
def out(name,x,sr):
    x=x/np.abs(x).max()*.72; f=int(.004*sr); x[:f]*=np.linspace(0,1,f); x[-3*f:]*=np.linspace(1,0,3*f); sf.write(O+name+'.wav',x,sr,subtype='PCM_16')
for who,k,last,text in(('hanhan','hh','停','三。二。停！'),('hanhan','hh','开球','三。二。开球！'),('jiaxun','jx','跑','三。二。跑！')):
    best=None; R=sp(resample_poly(ref(who,24000)[0],2,3).astype(np.float32),16000)
    for i in range(14):
        a,sr=gen(t,who,text,8,.8); S,w=segs(a,sr)
        if len(S)!=3: continue
        P=[a[max(0,s-2)*w:(z+6)*w] for s,z in S]; h=[hear(r,np.concatenate([np.zeros(4000,np.float32),resample_poly(p,2,3).astype(np.float32),np.zeros(4000,np.float32)]),16000) for p in P]; ok=[cer(x,y)==0 for x,y in zip(('三','二',last),h)]; d=[len(p)/sr for p in P]; s=float(sp(resample_poly(a,2,3).astype(np.float32),16000)@R); sc=sum(ok)+s-sum(max(0,x-.55) for x in d)
        if best is None or sc>best[0]: best=(sc,P,h,d,s,sr)
    sc,P,h,d,s,sr=best; print(who,last,h,[round(x,2) for x in d],round(s,2)); 
    for n,p in zip(('三','二',last),P):
        if not(last=='开球' and n!='开球'): out(f'v_{k}_{n}',p,sr)
