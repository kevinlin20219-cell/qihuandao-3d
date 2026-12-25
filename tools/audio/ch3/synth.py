"""第三章的乐器和工具：全部用算式合成，没有采样、没有外来素材。所有音都是单声道 float32，再由 Mix 摆位置、加混响。"""
import numpy as np
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
SR=44100; R=np.random.default_rng(7)
hz=lambda m:440*2**((m-69)/12)
def T(d): return np.arange(int(d*SR))/SR
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'bandpass',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'lowpass',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'highpass',fs=SR,output='sos'),x)
def fade(x,a=.004,r=.02):
    x=x.copy(); n=max(1,int(a*SR)); m=max(1,int(r*SR)); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m); return x
def celesta(m,d=2.2,v=1.):
    f=hz(m); t=T(d); k=min(1.,900/f)
    x=np.sin(2*np.pi*f*t)*np.exp(-t*2.2)+.34*np.sin(2*np.pi*f*2.0*t+.3)*np.exp(-t*3.6)+.20*k*np.sin(2*np.pi*f*4.02*t)*np.exp(-t*7)+.09*k*np.sin(2*np.pi*f*6.8*t)*np.exp(-t*14)
    c=bp(R.normal(size=int(.02*SR)),2000,7000)*np.exp(-T(.02)*220)*.10; x[:len(c)]+=c; return fade(x*v*.30,.002,.08)
def glock(m,d=2.6,v=1.):
    f=hz(m); t=T(d); return fade((np.sin(2*np.pi*f*t)*np.exp(-t*2.0)+.30*np.sin(2*np.pi*f*2.756*t)*np.exp(-t*5)+.14*np.sin(2*np.pi*f*5.404*t)*np.exp(-t*11))*v*.24,.0015,.1)
def pluck(m,d=2.,v=1.,bright=.5,damp=.996):
    """拨弦（Karplus-Strong）：竖琴、拨奏弦乐共用"""
    f=hz(m); N=SR/f-.5; n=int(N); fr=N-n; L=int(d*SR); ex=np.zeros(L); b=R.uniform(-1,1,n); b=lp(np.tile(b,3),min(16000,f*(3+14*bright)))[n:2*n]; b-=b.mean(); ex[:n]=b[:L]
    den=np.zeros(n+3); den[0]=1; den[n]=-damp*.5*(1-fr); den[n+1]=-damp*.5; den[n+2]=-damp*.5*fr; x=lfilter([1.],den,ex); return fade(x/max(1e-6,np.abs(x).max())*v*.34,.001,.06)
harp=lambda m,d=2.6,v=1.: pluck(m,d,v,.35,.9975)
def pizz(m,d=.55,v=1.): x=pluck(m,d,v,.18,.985); t=T(len(x)/SR)[:len(x)]; return x*np.exp(-t*5.5)*1.25
def flute(m,d,v=1.,vib=1.):
    f=hz(m); t=T(d+.12); e=np.minimum(1,t/.09)*np.where(t>d-.04,np.exp(-(t-d+.04)*16),1); vb=np.clip((t-.25)/.4,0,1)*.0055*vib*np.sin(2*np.pi*5.1*t+R.uniform(0,6)); ph=2*np.pi*np.cumsum(f*(1+vb-.012*np.exp(-t*26)))/SR
    x=np.sin(ph)+.22*np.sin(2*ph+.4)+.10*np.sin(3*ph)+.03*np.sin(4*ph); x*=1+.06*np.sin(2*np.pi*5.1*t); br=bp(R.normal(size=len(t)),f*1.6,min(18000,f*6))*.045; return fade((x*.20+br*.5)*e*v,.01,.05)
def clar(m,d,v=1.):
    f=hz(m); t=T(d+.08); e=np.minimum(1,t/.035)*np.where(t>d-.03,np.exp(-(t-d+.03)*26),1); ph=2*np.pi*f*t+.05*np.sin(2*np.pi*4.6*t)*np.clip((t-.3)/.4,0,1); x=sum(a*np.sin(k*ph) for k,a in((1,1),(2,.06),(3,.42),(4,.05),(5,.20),(7,.08),(9,.03))); return fade(lp(x,2600)*e*v*.15,.008,.04)
def strings(m,d,v=1.,at=.7,rl=1.0,cut=2200):
    """弦乐群：6 把琴各差一点点音高和相位"""
    f=hz(m); t=T(d+rl); e=np.minimum(1,(t/at))**1.3*np.where(t>d,np.clip(1-(t-d)/rl,0,1)**1.5,1); y=np.zeros(len(t)); H=int(min(16,9000/f))
    for q in range(6):
        ph=2*np.pi*f*2**(R.normal(0,5)/1200)*t+R.uniform(0,6.28)+.7*np.sin(2*np.pi*(4.6+R.uniform(0,1.1))*t+R.uniform(0,6))*.35
        for h in range(1,H+1): y+=np.sin(h*ph+R.uniform(0,6.28))/h**1.35
    return lp(y,cut)*e*v*.030
def bass(m,d,v=1.): f=hz(m); t=T(d+.25); e=np.minimum(1,t/.02)*np.exp(-t*.9)*np.where(t>d,np.exp(-(t-d)*14),1); return fade((np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)*np.exp(-t*3)+.10*np.sin(6*np.pi*f*t)*np.exp(-t*6))*e*v*.30,.006,.05)
def shaker(v=1.,d=.09): return fade(hp(R.normal(size=int(d*SR)),5200)*np.exp(-T(d)*42)*v*.10,.004,.02)
def block(v=1.,f=880): t=T(.16); return fade((np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.51*t))*np.exp(-t*46)*v*.20,.001,.02)
def tick(v=1.,hi=True): t=T(.05); return fade((np.sin(2*np.pi*(3100 if hi else 2300)*t)*np.exp(-t*160)+bp(R.normal(size=len(t)),2500,8000)*np.exp(-t*240)*.8)*v*.13,.0006,.01)
def timp(m,d=2.,v=1.): f=hz(m); t=T(d); return fade(np.sin(2*np.pi*(f*t+f*.05*(1-np.exp(-t*18))/18))*np.exp(-t*2.6)*v*.42+lp(R.normal(size=len(t)),300)*np.exp(-t*30)*.2*v,.003,.1)
def swell(d,v=1.): n=int(d*SR); return hp(R.normal(size=n),3500)*np.linspace(0,1,n)**2.6*v*.05
def ir(d=2.8,seed=3,cut=5200):
    r=np.random.default_rng(seed); t=T(d); return np.stack([lp(r.normal(size=len(t)),cut)*np.exp(-t*(6.9/d))*np.minimum(1,t/.012) for _ in(0,1)])
class Mix:
    def __init__(s,sec,wet=.30,room=2.8): s.n=int((sec+room+.5)*SR); s.d=np.zeros((2,s.n)); s.w=np.zeros((2,s.n)); s.wet=wet; s.room=room
    def add(s,x,at,pan=0.,send=1.):
        i=max(0,int(at*SR)); x=x[:max(0,s.n-i)]
        if len(x)==0: return
        a=(pan+1)*np.pi/4; L,Rr=np.cos(a)*1.2,np.sin(a)*1.2; s.d[0,i:i+len(x)]+=x*L; s.d[1,i:i+len(x)]+=x*Rr; s.w[0,i:i+len(x)]+=x*L*send; s.w[1,i:i+len(x)]+=x*Rr*send
    def out(s,rms=-23.):
        h=ir(s.room); h/=np.sqrt((h**2).sum(1,keepdims=True)); y=s.d+s.wet*np.stack([fftconvolve(s.w[c],h[c])[:s.n] for c in(0,1)])
        y=hp(y,32); k=10**(rms/20)/np.sqrt((y**2).mean()+1e-12); y*=k; pk=np.abs(y).max()
        if pk>.86: y=np.tanh(y/.86*1.05)*.86/np.tanh(1.05) if pk<1.4 else y*(.86/pk)
        return y
