"""甲溯的口头禅「哼，你们太坏了！」（用户 12-26 21:28：要生气、抱怨，「太坏了」拉长一点）。
合成工具不会演情绪，所以分两步：先多念几十遍挑一遍底子好的，再用 WORLD 声码器一个字一个字地调：拖多长、音高怎么走、多用力。
用法：python3 tts_angry.py [几个版本]  → /home/claude/tts/angry/*.wav；选定后 python3 tts_angry.py use a"""
import sys,json,hashlib; sys.path.insert(0,'/home/claude/tts'); from tts_common import *; import pyworld as pw
from scipy.signal import resample_poly,butter,sosfiltfilt
O=T+'angry/'; W='jiashuo'; SAY='哼，你们太坏了！'
if sys.argv[1:2]==['use']:
    J=json.load(open(T+'meta.json')); a,sr=sf.read(O+sys.argv[2]+'.wav'); f=hashlib.md5((W+'|'+SAY).encode()).hexdigest()[:12]+'.wav'; sf.write(T+'out/'+f,a,sr); J[W+'|'+SAY]=dict(file=f,cer=0,sim=.6,dur=round(len(a)/sr,2),heard='',tries=1,cps=3); json.dump(J,open(T+'meta.json','w'),ensure_ascii=False,indent=0); sys.exit()
rs=lambda a:resample_poly(a,2,3).astype(np.float32); pad=np.zeros(3200,np.float32); r=asr(); sp=spk(); R=sp(ref(W,16000)[0],16000)
def listen(a):
    s=r.create_stream(); s.accept_waveform(16000,np.concatenate([pad,rs(a),pad]).astype(np.float32)); r.decode_stream(s); return s.result.text,[t-.2 for t in s.result.timestamps],s.result.tokens
B=O+'base.npz'
if not os.path.exists(B):
    t=tts(2); best=[]
    for i in range(40):
        a,sr=gen(t,W,('哼！你们，太坏了！','哼！你们太坏了！')[i%2],10,(.72,.80,.88)[i%3]); h,ts,tk=listen(a); c=cer('你们太坏了',re.sub('哼','',norm(h)))
        if c>0 or not norm(h).startswith('哼') or len([x for x in tk if norm(x)])!=6: continue
        s=float(sp(rs(a),16000)@R); f,_=pw.harvest(a.astype(float),sr,f0_floor=140,f0_ceil=700); v=f[f>0]; best.append((s+.12*np.log2(np.percentile(v,95)/np.percentile(v,20)),s,a,sr))
    best.sort(key=lambda x:-x[0]); print('能用的底子',len(best),[round(b[1],2) for b in best[:6]]); np.savez(B,**{f'a{i}':b[2] for i,b in enumerate(best[:6])},sr=best[0][3])
Z_=np.load(B); sr=int(Z_['sr'])
def syl(a):
    """六个字各从哪里到哪里：先问识别器，再挪到附近声音最弱的地方"""
    h,ts,tk=listen(a); ts=[x for x,k in zip(ts,tk) if norm(k)]; w=int(.005*sr); e=np.sqrt(np.convolve(a.astype(float)**2,np.ones(w*3)/(w*3),'same')); out=[]
    for i,x in enumerate(ts): lo,hi=int(max(0,x-.10)*sr),int((x+.07)*sr); seg=e[lo:hi:w]; out.append((lo+int(np.argmin(seg))*w)/sr if len(seg) else x)
    out[0]=max(0,(np.where(e>e.max()*.03)[0][0])/sr-.01); end=(np.where(e>e.max()*.02)[0][-1])/sr+.02; return out+[end]
def act(a,V):
    """V：每个字 (拉长几倍, 音高起, 中, 落（相对平时说话）, 多用力 dB)；哼后面停顿多久"""
    x=a.astype(np.float64); f,t=pw.harvest(x,sr,f0_floor=140,f0_ceil=700); f=pw.stonemask(x,f,t,sr); S=pw.cheaptrick(x,f,t,sr); A=pw.d4c(x,f,t,sr); b=syl(a); fr=np.median(f[f>0]); dt=.005; F=[];SS=[];AA=[];G=[]
    for i,(k,p0,p1,p2,db) in enumerate(V['syl']):
        i0,i1=int(b[i]/dt),int(b[i+1]/dt); 
        if i==0: v=np.where(f[i0:i1]>0)[0]; i1=min(i1,i0+(v[-1] if len(v) else i1-i0)+6)
        n=i1-i0; on=int(.045/dt) if i in(3,4) else int(.02/dt); on=min(on,n//3); m=on+int((n-on)*k); src=np.concatenate([np.arange(on),on+(np.arange(m-on)/(m-on))**V.get('late',1.)*(n-on-1)])+i0; u=np.arange(m)/max(1,m-1); q0=np.floor(src).astype(int); q1=np.minimum(q0+1,len(f)-1); w_=(src-q0)[:,None]; q1=np.minimum(q1,len(f)-1); q0=np.minimum(q0,len(f)-1)
        ff=np.where((f[q0]>0)&(f[q1]>0),f[q0]*(1-w_[:,0])+f[q1]*w_[:,0],np.maximum(f[q0],f[q1])*((w_[:,0]<.5)*(f[q0]>0)+(w_[:,0]>=.5)*(f[q1]>0))); tgt=fr*np.exp(np.interp(u,[0,.38,1],np.log([p0,p1,p2]))); vb=1+V.get('vib',.0)*np.sin(2*np.pi*5.6*np.arange(m)*dt)*np.clip((u-.35)*2,0,1)*(i==5); mix=V.get('mix',.75); fo=np.where(ff>0,np.exp(np.log(tgt)*mix+np.log(np.maximum(ff,1))*(1-mix))*vb,0)
        F.append(fo); SS.append(np.exp(np.log(S[q0]+1e-16)*(1-w_)+np.log(S[q1]+1e-16)*w_)); AA.append(A[q0]*(1-w_)+A[q1]*w_); g=np.interp(u,[0,.15,.6,1],[db-1,db+1.5,db,db-(9 if i in(0,5) else 2)]); G.append(g)
        if i==0: z=int(V['gap']/dt); F.append(np.zeros(z)); SS.append(np.full((z,S.shape[1]),1e-14)); AA.append(np.ones((z,S.shape[1]))); G.append(np.full(z,-60.))
    F,SS,AA,G=map(np.concatenate,(F,SS,AA,G)); G=np.convolve(np.pad(G,4,'edge'),np.ones(9)/9,'valid'); hz=np.linspace(0,sr/2,S.shape[1]); tilt=np.interp(hz,[0,900,2200,5200,sr/2],[0,0,V['edge'],V['edge']*.9,0]); L=F>0; k=np.convolve(L,np.ones(5)/5,'same'); lf=np.interp(np.arange(len(F)),np.where(L)[0],np.log(F[L])); lf=np.convolve(np.pad(lf,3,'edge'),np.ones(7)/7,'valid'); F=np.where(L,np.exp(lf),0); AA=np.clip(AA*V.get('air',.8),1e-4,1)
    y=pw.synthesize(F,(SS*10**((G[:,None]+tilt[None])/10)).copy(order='C'),AA.copy(order='C'),sr,5.0); y=y/np.abs(y).max()*.8; dr=V.get('drive',1.4); y=np.tanh(y*dr)/np.tanh(dr)*.8; return y.astype(np.float32)
# 每个字：哼 你 们 太 坏 了
VER=dict(
 a=dict(gap=.16,edge=3.,syl=[(1.0,1.30,1.22,.86,2),(1.0,1.00,1.02,1.05,0),(1.05,1.06,1.05,1.02,0),(1.75,1.40,1.48,1.12,3),(1.9,1.50,1.42,.92,3.5),(2.3,1.06,1.10,.80,0)],vib=.012),
 b=dict(gap=.20,edge=4.,syl=[(.95,1.38,1.25,.80,3),(.95,.98,1.02,1.04,0),(1.0,1.05,1.04,1.02,0),(2.1,1.46,1.58,1.18,4),(2.2,1.62,1.50,.98,4),(2.6,1.12,1.18,.78,1)],vib=.015),
 # 用户 12-27 00:30：像撒娇，好；但「太坏了」太慢，稍微快一点 → d（在 b 的基础上收短）
 d=dict(gap=.17,edge=4.,syl=[(.95,1.38,1.25,.80,3),(.95,.98,1.02,1.04,0),(1.0,1.05,1.04,1.02,0),(1.45,1.46,1.58,1.18,4),(1.55,1.62,1.50,.98,4),(1.75,1.12,1.18,.78,1)],vib=.015),
 e=dict(gap=.18,edge=4.,syl=[(.95,1.38,1.25,.80,3),(.95,.98,1.02,1.04,0),(1.0,1.05,1.04,1.02,0),(1.65,1.46,1.58,1.18,4),(1.75,1.62,1.50,.98,4),(2.0,1.12,1.18,.78,1)],vib=.015),
 c=dict(gap=.18,edge=3.5,syl=[(1.0,1.25,1.18,.84,3),(1.05,.96,1.00,1.02,0),(1.05,1.02,1.03,1.00,0),(1.9,1.30,1.52,1.20,3.5),(2.4,1.55,1.50,.88,4),(2.0,.98,1.00,.74,0)],vib=.01))
res=[]
for i in range(len(Z_.files)-1):
    a=Z_[f'a{i}']; b=syl(a)
    for k,V in VER.items(): y=act(a,V); h,ts,_=listen(y); s=float(sp(rs(y),16000)@R); c=cer(SAY,h); sf.write(f'{O}{i}{k}.wav',y,sr); res.append((s-c*2,f'{i}{k}',h,round(s,2),round(len(y)/sr,2),[round(q-p,2) for p,q in zip(b,b[1:])]))
for x in sorted(res,reverse=True)[:12]: print(*x[1:])
