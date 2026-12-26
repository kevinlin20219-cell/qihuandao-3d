"""第一、二章多出来的乐器和小工具：钢琴、尼龙吉他、木琴、低音提琴拨奏。全部用算式合成，没有采样。
弦乐、长笛、单簧管、竖琴、八音盒、混响借用 ../ch3/synth.py（只读，不改它）。"""
import sys, os, json
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ch3'))
from functools import lru_cache
from synth import *
import soundfile as sf
N={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}; N.update({'Db':1,'Eb':3,'Gb':6,'Ab':8,'Bb':10})
nt=lambda s:N[s[:-1]]+12*(int(s[-1])+1)
def seq(txt):
    """'A4:1 r:.5 | D5:2' → [(音, 起拍, 拍数)]；竖线只是给人看的小节线"""
    t=0; o=[]
    for w in txt.split():
        if w=='|': continue
        a,b=w.split(':'); b=float(b)
        if a!='r': o.append((nt(a),t,b))
        t+=b
    return o
def beats(txt): return sum(float(w.split(':')[1]) for w in txt.split() if w!='|')
@lru_cache(maxsize=None)
def _piano(m,b,soft):
    """钢琴一个音：泛音略微偏高（琴弦有硬度），每个音三根弦差一点点，先快后慢地衰减，加琴槌的闷响"""
    r=np.random.default_rng(m*31+b); f=hz(m); v=b/8; d=min(6.,2.2+(84-m)*.075); t=T(d); B=.00022*2**((m-60)/9); y=np.zeros(len(t)); H=int(min(26,9500/f)); cut=(900+3600*v**1.5)*(.62 if soft else 1)*2**((m-60)/30)
    for h in range(1,H+1):
        fh=f*h*np.sqrt(1+B*h*h)
        if fh>15000: break
        a=np.abs(np.sin(np.pi*h*.121))/h**.72*np.exp(-fh/cut); k1=(.95+.55*(m-48)/24)*(1+.22*h); k2=k1*.24
        for det,g in((-.35,.8),(.05,1.),(.42,.7)): y+=a*g*np.sin(2*np.pi*fh*2**(det/1200)*t+r.uniform(0,.5))*(.72*np.exp(-t*k1*1.5)+.28*np.exp(-t*k2*1.5))
    kn=lp(r.normal(size=int(.06*SR)),420)*np.exp(-T(.06)*70)*(.25+.5*v); y[:len(kn)]+=kn*np.abs(y).max()*.9; y*=1-np.exp(-t*900); return y/np.abs(y).max()
def piano(m,d,v=1.,soft=True):
    """d 是按住的时长；松手后很快收住，踏板的感觉靠混响"""
    b=int(np.clip(round(v*8),1,8)); x=_piano(m,b,soft); L=min(len(x),int((d+.34)*SR)); y=x[:L].copy(); t=T(L/SR)[:L]; y*=np.where(t>d,np.exp(-(t-d)*13),1); return fade(y*v*.36,.0008,.05)
@lru_cache(maxsize=None)
def _gtr(m,b):
    x=pluck(m,2.6,1.,.16+.05*b,.9968 if m<60 else .9955); y=x+.55*bp(x,85,135)+.40*bp(x,180,260)+.16*bp(x,900,1900); t=T(len(y)/SR)[:len(y)]; k=bp(np.random.default_rng(m).normal(size=int(.01*SR)),700,3200)*np.exp(-T(.01)*380)*.10; y[:len(k)]+=k; y=lp(y*np.exp(-t*.5),5200); return y/np.abs(y).max()
def guitar(m,d=1.8,v=1.):
    """尼龙弦吉他：拨弦加琴箱的共鸣"""
    x=_gtr(m,int(np.clip(round(v*5),1,5))); L=min(len(x),int((d+.12)*SR)); y=x[:L].copy(); t=T(L/SR)[:L]; y*=np.where(t>d,np.exp(-(t-d)*22),1); return fade(y*v*.36,.0008,.05)
def marimba(m,d=1.1,v=1.,hard=.5):
    f=hz(m); t=T(d); k=3.2+max(0,m-60)*.10; x=np.sin(2*np.pi*f*t)*np.exp(-t*k)+.26*hard*2*np.sin(2*np.pi*f*3.93*t+.2)*np.exp(-t*k*3.2)+.07*hard*2*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*k*7)
    c=lp(R.normal(size=int(.018*SR)),2600)*np.exp(-T(.018)*260)*.22; x[:len(c)]+=c; return fade(x*v*.34,.0015,.05)
def dbass(m,d=.9,v=1.):
    """低音提琴拨奏：圆、短，手机小喇叭也听得见一点泛音"""
    f=hz(m); t=T(d); x=np.sin(2*np.pi*f*t)*np.exp(-t*3.2)+.5*np.sin(4*np.pi*f*t+.2)*np.exp(-t*5)+.25*np.sin(6*np.pi*f*t)*np.exp(-t*8)+.10*np.sin(8*np.pi*f*t)*np.exp(-t*12); c=lp(R.normal(size=int(.03*SR)),700)*np.exp(-T(.03)*150)*.3; x[:len(c)]+=c; return fade(x*v*.34,.004,.08)
Pn=lambda i,a=.5:a*np.sin(i*2.39)
J=lambda s=.006:float(R.normal(0,s))
def mk(nbeats,q,wet=.32,room=2.6): m=Mix(nbeats*q,wet,room); m.len=nbeats*q; return m
def line(m,txt,b0,q,f,phrase=16,amt=.16):
    """旋律：每一句中间稍响、两头稍轻，高音稍响，像人在呼吸。f(音, 秒, 时长秒, 力度倍数)"""
    S=seq(txt); hi=max(x for x,_,_ in S); lo=min(x for x,_,_ in S)
    for x,b,d in S: p=(b%phrase)/phrase; f(x,(b0+b)*q+J(.006),d*q,1-amt+amt*np.sin(np.pi*min(1,p*1.15+.08))+.10*(x-lo)/max(1,hi-lo))
def pad(m,n,t,d,v=.45,cut=1500,at=.9): [m.add(strings(x,d,v,at,1.2,cut),t,Pn(x),1.2) for x in n]
def render(ALL,O,only=None):
    os.makedirs(O,exist_ok=True); p=O+'/music_len.json'; L=json.load(open(p)) if os.path.exists(p) else {}
    for k in only or ALL:
        f,r=ALL[k]; m=f(); y=m.out(r); sf.write(f'{O}/{k}.wav',y.T.astype('f4'),SR,subtype='PCM_16'); L[k]=round(m.len,5); print(k,round(m.len,1),'秒 峰值',round(float(np.abs(y).max()),2),flush=True)
    json.dump(L,open(p,'w'))
