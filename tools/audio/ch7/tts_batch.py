import sys,json,os,time; sys.path.insert(0,'/home/claude/tts'); from tts_common import *
O=T+'out/'; os.makedirs(O,exist_ok=True); L=json.load(open(T+'lines.json')); M=T+'meta.json'; J=json.load(open(M)) if os.path.exists(M) else {}
t=tts(2); r=asr(); sp=spk(); R16={w:sp(ref(w,16000)[0],16000) for w in REF}
def rs(a,sr): 
    from scipy.signal import resample_poly; return resample_poly(a,2,3).astype(np.float32) if sr==24000 else a
def trim(a,sr):
    w=int(.01*sr); n=len(a)//w; e=np.sqrt((a[:n*w].reshape(n,w)**2).mean(1)); th=max(.004,e.max()*.018); k=np.where(e>th)[0]
    if len(k)==0: return a
    s=max(0,k[0]-2); z=min(n,k[-1]+6); b=a[s*w:z*w]; e=e[s:z]; q=e<=th; o=[]; run=0 # 中间停顿最多 0.42 秒
    for i in range(z-s):
        run=run+1 if q[i] else 0
        if run<=42: o.append(b[i*w:(i+1)*w])
    return np.concatenate(o)
want=lambda l: l['character']+'|'+l['say']; only=set(sys.argv[1:])
RE=os.environ.get('REROLL'); SPEED=dict(oudi=.80,beibei=.94); TOP=dict(oudi=4.9)   # 用户在第六章说过：欧弟要慢，约一秒四个字
def f0(a,sr):
    w=int(.04*sr); h=int(.02*sr); o=[]
    for i in range(0,len(a)-w,h):
        x=a[i:i+w]*np.hanning(w)
        if (x**2).mean()<1e-4: continue
        c=np.fft.irfft(np.abs(np.fft.rfft(x,2*w))**2)[:w]; lo,hi=int(sr/600),int(sr/90); k=lo+int(np.argmax(c[lo:hi]))
        if c[k]>.45*c[0]: o.append(sr/k)
    return float(np.median(o)) if len(o)>4 else 0
RF={w:f0(ref(w,24000)[0],24000) for w in REF}
t0=time.time(); lim=float(os.environ.get('LIM','1e9')); done=0
for l in L:
    k=want(l)
    if (k in J and l['id'] not in only) : continue
    if only and l['id'] not in only: continue
    if time.time()-t0>lim: break
    best=None; n=len(norm(l['say'])); tries=9 if RE else 5 if n<=6 else 4
    for i in range(tries):
        sp0=SPEED.get(l['character'],1.); a,sr=gen(t,l['character'],l['say'],8,(.92 if n<=5 else 1.0)*sp0); a=trim(a,sr); d=len(a)/sr; h=hear(r,rs(a,sr),16000); c=cer(l['say'],h); s=float(sp(rs(a,sr),16000)@R16[l['character']]); cps=n/max(.1,d); bad=(cps>TOP.get(l['character'],6.6))+(cps<2.2 and n>4); pf=f0(a,sr); pd=abs(np.log(pf/RF[l['character']])) if pf else .1; bad+=pd>.24; sc=(c+bad*.3)*2-s+pd*.5
        if best is None or sc<best[0]: best=(sc,a,sr,c,s,d,h,i)
        if c==0 and s>=(.62 if n>8 else .5) and not bad: break
    sc,a,sr,c,s,d,h,i=best; f=f"{abs(hash(k))%10**10}.wav"; import hashlib; f=hashlib.md5(k.encode()).hexdigest()[:12]+'.wav'; sf.write(O+f,a,sr); J[k]=dict(file=f,cer=round(c,3),sim=round(s,3),dur=round(d,2),heard=h,tries=i+1,cps=round(n/d,1)); done+=1
    if done%10==0: json.dump(J,open(M,'w'),ensure_ascii=False,indent=0); print(done,round(time.time()-t0),'秒',flush=True)
json.dump(J,open(M,'w'),ensure_ascii=False,indent=0); print('完',len(J))
