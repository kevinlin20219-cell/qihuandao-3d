"""把挑出来的那条里「紧」这一个音节的音高压成第三声（低而平），后面的「了」轻轻抬一点。用法：python3 tone_fix.py 编号…"""
import sys; IDS=sys.argv[1:]; sys.argv=['x','']; from tone_pick import *
import glob,pyworld as pw
S=json.load(open(T+'lines.json')); L={l['id']:l for l in S}; sp=spk(); C={}
for f in glob.glob('/tmp/jin/best_*.json'):
    for i,b in json.load(open(f)).items(): C.setdefault(i,[]).extend(b)
R16={}; out={}
for id in IDS:
    l=L[id]; w=l['character']; R16.setdefault(w,sp(ref(w,16000)[0],16000)); best=None
    for z in sorted(C[id],key=lambda z:z[0])[:6]:
        a,sr=sf.read(z[1]); a=np.asarray(a,np.float64); s=R.create_stream(); s.accept_waveform(16000,r16(a.astype(np.float32))); R.decode_stream(s); tk,ts=list(s.result.tokens),list(s.result.timestamps)
        j=[i for i,c in enumerate(tk) if c in '紧近进今尽']
        if len(j)!=1: continue
        j=j[0]; F,t=pw.harvest(a,sr,f0_floor=90,f0_ceil=650,frame_period=5); F=pw.stonemask(a,F,t,sr); P=pw.cheaptrick(a,F,t,sr); Q=pw.d4c(a,F,t,sr)
        t0=ts[j]; t1=ts[j+1] if j+1<len(ts) else len(a)/sr
        for dt in (0,.05):
            for hi,lo,le in ((-1,-4.5,-1.5),(0,-4,-2),(-1.5,-5,-2)):
                i0,i1=int((t0+.02)/.005),int((t1+dt)/.005); v=[i for i in range(i0,min(i1,len(F))) if F[i]>0]
                if len(v)<8: continue
                G=F.copy(); base=BASE[w]; n=len(v)
                for q,i in enumerate(v): x=q/(n-1); st=hi+(lo-hi)*min(1,x/.45) ; G[i]=base*2**(st/12)
                e=min(len(F),i1+36); u=[i for i in range(i1,e) if F[i]>0]
                for q,i in enumerate(u): m=(1-q/36)**.7; tgt=base*2**((lo+(le-lo)*min(1,q/8))/12); G[i]=np.exp(np.log(F[i])*(1-m)+np.log(tgt)*m)
                y=pw.synthesize(G,P,Q,sr,5); y=np.pad(y,(0,max(0,len(a)-len(y))))[:len(a)]; k=np.zeros(len(a)); s0,s1=int((v[0]*.005-.02)*sr),int(min(e*.005+.02,len(a)/sr)*sr); k[max(0,s0):s1]=1; ww=int(.012*sr); k=np.convolve(k,np.hanning(ww)/np.hanning(ww).sum(),'same'); b=(a*(1-k)+y*k).astype(np.float32)
                h,o=look(b,w); 
                if len(o)!=1 or o[0]['头'] is None: continue
                c=cer(l['say'],h); si=float(sp(r16(b),16000)@R16[w]); sc=c*4+(o[0]['字']!='紧')*2-si+max(0,o[0]['头']+.5)*.3+max(0,o[0]['低']+3)*.3
                if best is None or sc<best[0]: best=(sc,b,h,o[0],si,z[0],z[4])
    if best: sf.write(f'/tmp/jin/fix_{id}.wav',best[1],24000); print(id,round(best[0],2),best[2],best[3],'音色',round(best[4],2),'原',best[6],flush=True)
    else: print(id,'没有')
