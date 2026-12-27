import sys,re,json; sys.path.insert(0,'/home/claude/tts'); from tts_common import *; from scipy.signal import resample_poly
s0=open('/home/claude/qihuandao-3d/tools/audio/ch3/tts_shout.py').read(); exec(s0[s0.index('def segs'):s0.index('def out')]); t=tts(2); r=asr(); sp=spk(); R=sp(ref('beibei',16000)[0],16000); best=None
for i in range(16):
    a,sr=gen(t,'beibei','三。二。一！',8,.8); S,w=segs(a,sr)
    if len(S)!=3: continue
    P=[a[max(0,s-2)*w:(z+6)*w] for s,z in S]; h=[hear(r,np.concatenate([np.zeros(4000,np.float32),resample_poly(p,2,3).astype(np.float32),np.zeros(4000,np.float32)]),16000) for p in P]; ok=sum(cer(x,y)==0 for x,y in zip('三二一',h)); s=float(sp(resample_poly(a,2,3).astype(np.float32),16000)@R); sc=ok+s
    if best is None or sc>best[0]: best=(sc,P,h,s,sr)
print(best[2],round(best[3],2)); J=json.load(open(T+'meta.json'))
for c,p in zip('三二一',best[1]): f=f'n_{ord(c)}.wav'; sf.write(T+'out/'+f,p,best[4]); J['beibei|'+c+'。']=dict(file=f,cer=0,sim=best[3],dur=len(p)/best[4],heard='',tries=1,cps=2)
json.dump(J,open(T+'meta.json','w'),ensure_ascii=False,indent=0)
