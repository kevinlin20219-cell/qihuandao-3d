"""开场动画的配乐和音效（34 秒，全部算式合成，没有采样）。主题 = 第七章「大树的歌」开头四个音（C G E C）。
前面一直只响三个音，最后那个 C 在 26.98 秒两只手握住时才落下，接完整主题。python3 score.py 输出.wav"""
import sys; from synth_base import *; import soundfile as sf
N={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}; nt=lambda s:N[s[:-1]]+12*(int(s[-1])+1); L=34.3
CH={'C':'C3 G3 C4 E4','C/E':'E3 G3 C4 E4','Cadd':'C3 G3 D4 E4','Am':'A2 E3 A3 C4','Am7':'A2 E3 G3 C4','F':'F2 C3 A3 C4','Fmaj':'F2 C3 A3 E4','Fadd':'F2 C3 G3 A3','G':'G2 D3 B3 D4','Gsus':'G2 D3 G3 C4','G/B':'B2 G3 B3 D4','Dm7':'D3 A3 C4 F4','Em':'E3 B3 E4 G4','Ab':'G#2 D#3 G#3 C4','Bb':'A#2 F3 A#3 D4'}; ch=lambda n:[nt(x) for x in CH[n].split()]
def horn(m,d,v=1.): f=hz(m); t=T(d+.5); e=np.minimum(1,t/.12)**1.2*np.where(t>d,np.exp(-(t-d)*6),1); ph=2*np.pi*np.cumsum(f*(1+.0025*np.sin(2*np.pi*4.2*t)-.010*np.exp(-t*9)))/SR; b=e**1.6; x=np.sin(ph)+b*(.6*np.sin(2*ph)+.4*np.sin(3*ph)+.22*np.sin(4*ph)+.12*np.sin(5*ph)+.06*np.sin(6*ph)); return fade(lp(x,2200)*e*v*.17,.01,.1)
def hum(m,d,v=1.,n=5,at=.5,rl=.9,cut=1900):
    f=hz(m); t=T(d+rl); e=np.minimum(1,t/at)**1.2*np.where(t>d,np.clip(1-(t-d)/rl,0,1)**1.5,1); y=np.zeros(len(t))
    for k in range(n): vb=.0045*np.clip((t-.3)/.6,0,1)*np.sin(2*np.pi*(4.7+R.uniform(0,.9))*t+R.uniform(0,6)); p=2*np.pi*np.cumsum(f*2**(R.normal(0,7)/1200)*(1+vb))/SR+R.uniform(0,6); y+=np.sin(p)+.5*np.sin(2*p+.3)+.22*np.sin(3*p)+.10*np.sin(4*p)
    return fade((lp(y/n,cut)*.24+bp(R.normal(size=len(t)),700,2600)*.007)*e*v,.02,.08)
def piano(m,d=3.5,v=1.):
    f=hz(m); t=T(d); x=np.zeros(len(t)); B=.00035
    for det in(-.7,.6):
        for k in range(1,int(min(14,9000/f))+1): fk=k*f*np.sqrt(1+B*k*k)*2**(det/1200); x+=np.sin(2*np.pi*fk*t+k*.7)*(1/k**1.25)*np.exp(-t*(.75+.42*k+f/900.))*(1-.55*(k==7))
    h=bp(R.normal(size=int(.03*SR)),200,2600)*np.exp(-T(.03)*150)*.35; x[:len(h)]+=h; return fade(lp(x,5200)*v*.20,.0015,.12)
def spic(m,v=1.,d=.16): f=hz(m); t=T(d+.12); y=sum(np.sin(h*2*np.pi*f*2**(R.normal(0,5)/1200)*t+R.uniform(0,6))/h**1.05 for _ in range(4) for h in range(1,int(min(18,8000/f))+1)); e=np.minimum(1,t/.008)*np.exp(-t*13); return fade((lp(y,3600)*.05+bp(R.normal(size=len(t)),1500,5000)*np.exp(-t*60)*.03)*e*v,.002,.03)
def drum(v=1.,f=58,d=1.1): t=T(d); return fade((np.sin(2*np.pi*(f*t+f*1.1*(1-np.exp(-t*26))/26))*np.exp(-t*5)*.9+lp(R.normal(size=len(t)),900)*np.exp(-t*38)*.45)*v*.62,.0012,.08)
def heart(v=1.): # 咚……（一声低沉遥远的心跳，后面跟一下轻的）
    t=T(1.5); a=np.sin(2*np.pi*(41*t+30*(1-np.exp(-t*22))/22))*np.exp(-t*4.2)+lp(R.normal(size=len(t)),140)*np.exp(-t*18)*.6; o=np.zeros(int(2.1*SR)); o[:len(a)]+=a; k=int(.27*SR); o[k:k+len(a)]+=a*.42; return fade(o*v*.8,.004,.3)
def noise(d,lo,hi,env): n=int(d*SR); x=bp(R.normal(size=n),lo,hi); return x/np.sqrt((x**2).mean())*np.interp(np.arange(n)/SR,*zip(*env))*.12
def whoosh(d,v=1.,lo=250,hi=2600,pk=.6): # 掠过
    n=int(d*SR); t=np.arange(n)/n; x=R.normal(size=n); y=np.zeros(n); e=np.where(t<pk,(t/pk)**2.2,((1-t)/(1-pk))**1.6)
    for a,b,c in((lo,hi*.35,(1-e)*.6),(hi*.3,hi,e)): z=bp(x,a,b); y+=z/np.sqrt((z**2).mean())*c
    return fade(y*e*v*.13,.01,.05)
def plip(f0=900,v=1.,d=.22): t=T(d); f=f0*(1+.9*np.exp(-((t-.03)/.05)**2)*0+t*4.5); return fade(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*24)*np.minimum(1,t/.004)*v*.3,.002,.03)
def step(v=1.): # 草地上的脚步
    t=T(.20); return fade((bp(R.normal(size=len(t)),900,6500)*np.exp(-((t-.045)/.04)**2)*.16+lp(R.normal(size=len(t)),220)*np.exp(-t*42)*.5)*v,.003,.05)
def chirp(f0,v=1.,n=3): # 小鸟叫：几声短促的上滑音
    o=np.zeros(int((.10*n+.12)*SR))
    for k in range(n): t=T(.07); f=f0*(1+.10*k)*(1+.35*np.sin(np.pi*t/.07)); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/.07)**1.5; i=int(.10*k*SR); o[i:i+len(y)]+=y*(1-.18*k)
    return fade(o*v*.09,.003,.03)
# 12-28 第六版：下面各段还按老时间写，这里换算到新时间表（edl.py）。森林接管了 16 拍的前半，雪山、天空树放慢两成，孩子那段多出一秒多
import edl; from edl import newt
def MAP(t,sfx=False): # 第七版：再换算一次（泥土快放、白雾剪短）；雪山那段回到原来的速度
    return 17.08+(t-18.)*1.008 if 18.<=t<20.4 else newt(MAP6(t,sfx))
def MAP6(t,sfx=False):
    if t<3.9: return max(.06,t-.417)
    if t<10.9: return t-.583
    if t<11.: return t-.44
    if t<(12.9 if sfx and t!=12.28 else 13.3): return t-.5
    if t<18.: return t-.708
    if t<20.4: return 17.33+(t-18.)*1.186
    if t<23.28: return 20.208+(t-20.44)*1.23
    if t<25.3: return t+.417
    if t<27.11: return t+1.1
    return t+1.792
CUTT=19.461
def cutadd(m,sfx=False): # 20.36 秒冲破云层：在那之前开始的声音全部掐断
    def f(x,at,pan=0.,send=1.,raw=False):
        at=newt(at) if raw else MAP(at,sfx)
        if at<CUTT: x=x[:max(0,int((CUTT+.42-at)*SR))]; x=fade(x,.0005,.40) if len(x)>40000 else fade(x,.0005,.02) if len(x)>2000 else x # 出云时留半秒尾巴，不硬切
        m.add(x,at,pan,send)
    return f
M=Mix(L,.34,3.0); A=cutadd(M); X=Mix(L,.18,1.8); S=cutadd(X,True); J=lambda s=.006:R.normal(0,s); P=lambda i,a=.5:a*np.sin(i*2.39)
def pad(c,t,d,v=.4,cut=1500,at=.6,up=12,rl=1.0): [A(strings(x+up,d,v,at,rl,cut),t,P(x),1.2) for x in ch(c)[1:]]
# —— 0–4 神秘 ——
# —— 实录音效（tools/film/sfx，全是 CC0）——
import os.path
_S={}
def rec(n,a=0.,b=5.,hi=60,lo=16000,rms=-20.,env=None,sp=1.):
    """取一段实录：起止秒、去低频、去高频、响度拉到 rms、包络 [(秒,量)]、变速变调"""
    if n not in _S: x,r=sf.read(os.path.join(os.path.dirname(os.path.abspath(sys.modules['edl'].__file__)),'sfx',n+'.ogg')); assert r==SR; _S[n]=x
    x=_S[n][int(a*SR):int(b*SR)].copy()
    if sp!=1.: x=np.interp(np.arange(0,len(x)-1,sp),np.arange(len(x)),x)
    x=bp(np.concatenate([np.zeros(400),x]),hi,min(lo,20000))[400:]; k=int(.1*SR); e=np.array([np.sqrt((x[i:i+k]**2).mean()) for i in range(0,max(1,len(x)-k),k)]); x=x/(np.sort(e)[-max(1,len(e)*2//5):].mean()+1e-6)*10**(rms/20)
    if env: x=x*np.interp(np.arange(len(x))/SR,*zip(*env))
    return fade(x,.012,.06)
def loop(n,d,**k): # 接长：两段交叉淡化
    a,b=k.pop('a',0.),k.pop('b',5.); e=k.pop('env',None); x=rec(n,a,b,**k); o=np.zeros(int(d*SR)+1); f=int(.35*SR); i=0; w=np.ones(len(x)); w[:f]=np.linspace(0,1,f)**.5; w[-f:]=np.linspace(1,0,f)**.5
    while i<len(o): m=min(len(x),len(o)-i); o[i:i+m]+=(x*w)[:m]; i+=len(x)-f
    return fade(o*(np.interp(np.arange(len(o))/SR,*zip(*e)) if e else 1.),.02,.08)
def calm(x,cut=(),up=8.): # 鸟叫：cut 里的几声（片段内的秒）拿掉；其余哪一声突然冒头，就压到不比平时高出 up 分贝
    from scipy.ndimage import uniform_filter1d as uf,minimum_filter1d as mf
    e=np.sqrt(uf(x**2,int(.03*SR))+1e-12); th=np.percentile(e,60)*10**(up/20); g=np.minimum(1,(th/e)**.85); t=np.arange(len(x))/SR
    for a_,b_ in cut: g=np.minimum(g,np.interp(t,[a_-.06,a_,b_,b_+.08],[1,.02,.02,1]))
    return x*uf(mf(g,int(.04*SR)),int(.04*SR))
ZR=Mix(L,.10,1.4); Z=lambda x,at,pan=0.,send=1.: ZR.add(x,newt(at),pan,send) # 时间按第六版的秒写
noise_=noise; noise=lambda *a_,**k_: noise_(*a_,**k_)*.30
chirp=lambda *a_,**k_: np.zeros(2000)
# 踩草（12-28 晚重做）：脚跟一记闷响＋草被压下去的沙沙声。落脚时刻是从画面里量的（steps.json，由 sc_hill.py feet 算），离镜头越远越轻越闷
GR=[rec('woodstep',a_,a_+.26,260,5200,-15) for a_ in(.17,1.14,2.04,3.0,3.62,4.52)]; HE=[rec('carpet',a_,a_+.22,60,1400,-15) for a_ in(3.78,4.13)]; _k=[0]
def step(v=1.,d=2.):
    _k[0]+=1; k=_k[0]; g=np.random.default_rng(1700+k); n=int(.30*SR); t=np.arange(n)/SR; o=np.zeros(n)
    x=GR[(k*5+k//6)%6]; sp=g.uniform(.86,1.04); x=np.interp(np.arange(0,len(x)-1,sp),np.arange(len(x)),x); x=x*np.interp(np.arange(len(x))/SR,[0,.018,.07,.16,.30],[0,1,.75,.30,0]); i=int(.012*SR); m=min(n-i,len(x)); o[i:i+m]+=x[:m]*.80
    h=HE[k%2]; h=np.interp(np.arange(0,len(h)-1,sp),np.arange(len(h)),h); m=min(n,len(h)); o[:m]+=h[:m]*np.exp(-t[:m]*14)*.75
    f=g.uniform(74,92); o+=np.sin(2*np.pi*f*(t+.10*(1-np.exp(-t*30))/30*4))*np.exp(-t*30)*np.minimum(1,t/.006)*.30
    return fade(lp(o,float(np.interp(d,[1,2.5,4,7],[5200,4200,2400,1300])))*v*g.uniform(.82,1.12),.004,.06)
# 森林 2.8–6.4
Z(calm(rec('woodbirds',0,4.1,900,12000,-25,[(0,0),(.7,1),(3.3,1),(4.1,0)]),[(3.58,3.95)]),2.75,-.35,1.6); Z(calm(rec('thrush',0.,1.25,1500,14000,-19),[]),3.72,.65,1.8); Z(calm(rec('chirps',2.95,4.4,1500,7000,-23),[(1.02,1.45)]),5.35,.4,1.6)
Z(rec('wetleaf',0.,.95,400,3600,-21,[(0,0),(.30,1),(.55,.6),(.95,0)]),3.35,0,.9); Z(rec('wetleaf',2.0,2.5,400,3600,-24,[(0,0),(.2,1),(.5,0)]),4.60,-.6,.9); Z(rec('wetleaf',3.0,3.75,400,3800,-20,[(0,0),(.3,1),(.75,0)]),5.92,0,.8)
# 叶子加速：真的风，起得慢、去得也慢，一阵比一阵近（3.3、4.5、5.5 秒最近）
def gust(a_,d_,pk_,v_,lo_=1500):
    x=rec('winterwind',a_,a_+d_,160,lo_,-20); n=len(x); u=np.arange(n)/n; e=np.where(u<pk_,np.sin(np.pi/2*np.clip(u/pk_,0,1))**2,np.cos(np.pi/2*np.clip((u-pk_)/(1-pk_),0,1))**2); y=lp(x,520)*(1-e)+x*e; return fade(y*e*v_,.05,.12)
Z(gust(.2,1.3,.55,.75,1200),2.70,.35,.7); Z(gust(1.5,1.4,.58,.95,1500),3.75,-.4,.7); Z(gust(2.6,1.9,.68,1.0,1800),4.55,.15,.6)
# 河、峡谷、瀑布 6.2–9.8
Z(loop('wave1',3.7,a=.5,b=2.6,hi=140,lo=9000,rms=-21,env=[(0,0),(.25,1),(2.2,1.1),(3.2,1.5),(3.7,0)]),6.15,-.25,.5); Z(loop('wave2',3.2,a=1.,b=3.4,hi=180,lo=6000,rms=-23,env=[(0,0),(.4,.8),(2.4,1.2),(3.2,0)]),6.5,.45,.5)
Z(rec('heavyrain',.8,2.6,90,7000,-15,[(0,0),(.55,.45),(.85,1.),(1.25,.95),(1.8,0)]),8.35,0,.4); Z(rec('wave3',2.2,3.6,60,7000,-15,[(0,0),(.7,1),(1.05,.9),(1.4,0)]),8.70,0,.4)
Z(rec('plunge',.72,1.9,50,9000,-14,[(0,1),(.35,.8),(1.18,0)]),9.70,0,.8); Z(rec('drops',1.65,2.9,120,1800,-23),10.0,.2,1.2)
# 出水、星夜
Z(rec('splash',2.92,3.75,250,8000,-18),10.48,0,1.1); Z(rec('drops',.0,1.2,300,5000,-26,[(0,1),(1.2,0)]),10.72,.4,1.4); Z(rec('drops',2.1,3.2,300,5000,-28,[(0,1),(1.1,0)]),11.25,-.5,1.4)
Z(loop('crickets',2.6,a=0,b=4.8,hi=2000,lo=9000,rms=-31,env=[(0,0),(.6,1),(2.0,1),(2.6,0)]),10.75,.3,1.); Z(loop('wave2',2.2,a=1.8,b=4.6,hi=200,lo=2500,rms=-34,env=[(0,0),(.5,1),(1.7,1),(2.2,0)]),10.9,-.2,1.)
# 温室：先听见鸟叫，光才扫过来
Z(calm(rec('thrush',3.35,4.25,1500,9000,-19),[]),12.42,.6,1.5); Z(calm(rec('birdsong',1.4,4.9,900,8000,-22,[(0,0),(.4,1),(2.8,1),(3.5,0)]),[]),12.55,-.3,1.3); 
# 樱花：风吹花叶；雪山：冬天的风
Z(rec('brightwind',2.6,4.9,400,1900,-25,[(0,0),(.5,1),(1.7,.9),(2.3,0)]),15.2,.3,.8); Z(loop('winterwind',3.6,a=0,b=4.8,hi=340,lo=5000,rms=-21,env=[(0,0),(.7,.75),(1.7,1.),(2.6,1.35),(2.95,.5),(3.6,0)]),16.75,-.2,.5); Z(loop('winterwind',3.1,a=.2,b=4.4,hi=600,lo=2600,rms=-26,env=[(0,0),(.6,.8),(1.7,1.1),(2.5,1.4),(2.75,.3),(3.1,0)]),17.1,.4,.5)
Z(loop('winterwind',3.6,a=.5,b=4.6,hi=150,lo=1800,rms=-31,env=[(0,0),(.5,1),(3.,1),(3.6,0)]),20.35,.2,1.) # 天空树：高处很轻的风
# 草坡：远处鸟叫、一点风，压在钢琴下面
Z(calm(rec('birdsong',.0,4.8,1000,12000,-24,[(0,0),(.6,1),(4.,1),(4.8,0)]),[(1.58,2.36)]),24.4,.5,1.4); Z(calm(rec('birdsong',.6,4.6,1000,12000,-26,[(0,0),(.6,1),(3.2,1),(4.,0)]),[(1.0,1.76)]),30.2,-.4,1.4)
A(heart(1.15),.10,0,.9); A(heart(.75),1.72,0,.9); pad('Cadd',.5,2.6,.20,900,1.6); A(strings(nt('C2'),3.0,.55,1.2,1.0,500),.6,0,.6)
for t,m,v in((.75,'C6',.42),(1.25,'G5',.38),(1.85,'E6',.46),(2.62,'D6',.22)): A(celesta(nt(m),3.4,v),t,P(t*7,.4),2.2); A(glock(nt(m)+12,3.,v*.22),t+.02,-P(t*7,.4),2.6)
for k in range(16): t=.5+k*.19+J(.05); A(glock(nt(['C7','D7','E7','G7','A7'][int(R.integers(5))]),1.5,.05+.03*R.random()),t,R.uniform(-.8,.8),3.)
S(noise(4.2,300,1400,[(0,0),(1.6,.10),(2.3,.35),(3.2,.22),(4.2,.7)]),0,.1,.5); S(plip(620,.5),2.60,.1,2.5); A(lp(swell(1.1,1.0),4500),2.9,0,1.); S(plip(1250,1.25,.3),3.93,0,3.); S(plip(820,.7,.3),4.03,.2,3.); S(lp(noise(1.1,1200,7500,[(0,0),(.3,.8),(.55,.5),(1.1,0)]),3200),3.70,0,.8) # 扑进树冠：叶子哗地一下
for t_,f_,v_,n_,p_ in((2.95,3300,.45,2,-.6),(3.35,4000,.6,3,.6),(3.95,2900,.65,2,-.7),(4.45,3700,.5,4,.7),(5.0,3100,.55,3,-.4),(5.75,3900,.45,2,.5)): S(chirp(f_,v_,n_),t_,p_,2.2,raw=True) # 林子里的鸟
for t_,v_,p_ in((3.62,.9,.6),(4.02,.7,-.6),(4.62,1.1,-.7),(5.14,1.25,.1),(5.34,.8,.5),(6.02,1.3,0.)): S(lp(whoosh(.50,v_*.10,300,4600),1500),t_-.30,p_,.6,raw=True) # 擦过树干、钻拱门、撞开蕨叶
S(lp(noise(3.6,1500,7000,[(0,0),(.5,.35),(2.4,.40),(3.1,.7),(3.35,.8),(3.6,0)]),3200),2.95,0,.5,raw=True) # 林子里的叶声
# —— 4–10.6 兴奋：16 拍 ——
q=6.6/16; T0=4.0
for b,c in enumerate(['Am','F','C/E','G']):
    n=ch(c); t=T0+b*4*q; pad(c,t,4*q,.46+.05*b,2000,.10); A(strings(n[0],4*q,.9,.06,.3,900),t,0,.5); A(strings(n[0]-12,4*q,.7,.06,.3,400),t,0,.3)
    ar=[n[1]+12,n[2]+12,n[3]+12,n[2]+12]
    for k in range(16): A(spic(ar[k%4]+(12 if k in(6,14) else 0),(.95 if k%4==0 else .62)*(1+.10*b)),t+k*q/4+J(.003),-.35+.1*(k%4),.7); (k%2==0) and A(spic(n[0]+12,.7),t+k*q/4,.3,.5)
    for k,v in((0,1.),(1.5,.55),(2,.7),(3,.6),(3.5,.75)): A(drum(v*(.72+.10*b),[58,72,58,72,82][int(k*2)%5]),t+k*q,P(k),.7)
    for k in range(8): A(shaker(.4 if k%2 else .22),t+k*q/2+J(.004),.45,.5)
for x,b,d,v in(('C5',0,1,.9),('G4',1,1,.85),('E5',2,1.8,1.),('C5',4,1,.9),('A4',5,1,.85),('F5',6,1.8,1.05),('G5',8,1,1.),('E5',9,1,.95),('C6',10,1.8,1.1),('B5',12,1,1.05),('D6',13,2.6,1.15)): A(horn(nt(x)-12,d*q*.95,v*1.05),T0+b*q,-.25,1.1); A(strings(nt(x),d*q*.95,.80*v,.07,.25,2500),T0+b*q,.25,1.)
A(timp(nt('A2'),2.,1.),T0,0,.8); 
S(noise(6.9,180,1800,[(0,0),(2.55,0),(3.0,1.1),(4.4,1.3),(5.3,1.7),(6.6,2.2),(6.9,0)]),4.,0,.3)
for t,v,p in((7.15,1.2,.7),(8.36,1.3,0),(8.9,.9,-.5),(9.35,1.0,.5)): S(whoosh(.62,v,260,3200),t-.37,p,.6)
for k in range(70): t=5.55+R.random()*.95; S(fade(bp(R.normal(size=900),2500,8000)*np.hanning(900)*.035,.002,.004),t,R.uniform(-.8,.8),1.) # 蝴蝶扑翅
S(noise(1.75,120,5200,[(0,0),(.7,1.1),(1.15,3.4),(1.5,5.2),(1.70,4.6),(1.75,0)]),8.72,0,.4); S(drum(1.25,44,1.6),10.30,0,1.); S(whoosh(.55,1.3,200,5200,.5),10.02,0,.6)
# 水下
u=noise(1.25,60,420,[(0,3.2),(.2,2.3),(.75,1.5),(1.05,.7),(1.25,0)]); S(u,10.30,0,.4)
for k in range(22): S(plip(300+500*R.random(),.35,.12),10.36+.62*R.random(),R.uniform(-.7,.7),1.2)
A(strings(nt('F2'),1.0,.6,.1,.4,300),10.36,0,.4); S(whoosh(.42,1.25,350,6500,.45),10.94,0,1.); S(noise(.9,1200,8000,[(0,0),(.02,1.1),(.2,.35),(.9,0)]),11.02,0,1.2) # 出水
# —— 11–13.4 星光湖 ——
S(noise(.9,700,7000,[(0,0),(.02,2.2),(.2,.8),(.9,0)]),10.99,0,1.2)
for i in range(9): S(plip(900+900*R.random(),.45,.16),11.1+R.random()*.9,R.uniform(-.8,.8),2.)
for t,c,d in((11.,'Fmaj',1.25),(12.2,'C/E',1.25)):
    pad(c,t,d,.42,1700,.35); n=ch(c); [A(hum(x+12,d,.42,5,.35,.7),t,P(x),1.5) for x in n[2:]]; A(bass(n[0],d,.5),t,0,.5); ar=[n[1],n[2],n[3],n[1]+12,n[2]+12,n[3]+12,n[2]+12,n[3]+12]
    for k in range(8): A(harp(ar[k]+12,2.4,.62),t+k*.15+J(),-.5+.13*k,1.6)
for t,m,v in((11.15,'C6',.52),(11.6,'G5',.55),(12.05,'E6',.55),(12.75,'D6',.42)): A(celesta(nt(m),3.,v),t,.2,2.); A(glock(nt(m)+12,2.6,v*.2),t+.01,-.3,2.4)
for k in range(12): A(glock(nt(['E7','G7','A7','C8','D7'][int(R.integers(5))]),1.4,.06),11.1+k*.19+J(.04),R.uniform(-.8,.8),3.)
S(whoosh(1.2,1.35,300,5200,.80),12.28,.4,.8); [S(chirp(f_,v_,n_),t_,p_,1.8) for t_,f_,v_,n_,p_ in((12.98,3100,.45,2,-.6),(13.30,3600,.8,3,.55),(13.86,2900,.7,2,-.4),(14.35,3900,.6,4,.7),(14.95,3300,.55,3,-.65))] # 温室的鸟叫先到; A(swell(.9,3.2),12.5,.2,1.)
# —— 13.4–16 温室 ——
for t,c,d in((13.38,'C',.95),(14.32,'Dm7',.85),(15.15,'G/B',.80)):
    pad(c,t,d,.44,2200,.15); n=ch(c); A(bass(n[0],d,.6),t,0,.5); [A(pizz(n[1+k%3]+12,.5,.9),t+k*d/4,P(k,.5),.9) for k in range(4)]
A(glock(nt('C6'),3.,.55),13.38,0,2.); [A(harp(nt('C5')+[0,2,4,7,9,12,14,16,19,21,24][k],1.6,.42),13.72+k*.052,-.5+.1*k,1.4) for k in range(11)] ; A(glock(nt('G7'),2.2,.18),13.70,.1,2.6); A(celesta(nt('C7'),2.4,.35),13.72,.1,2.2) # 金叶碰到土，嫩芽破土
for k,m in enumerate('G5 A5 B5 D6 E6 G6 A6 B6 D7'.split()): A(celesta(nt(m)-12,1.8,.70),14.42+k*.105,(-1)**k*.5,1.6); A(pizz(nt(m)-12,.4,.55),14.42+k*.105,(-1)**k*-.4,1.) # 花依次开
for x,t,d in(('C5',13.75,.42),('G5',14.15,.42),('E5',14.6,.75),('F5',15.3,.35),('G5',15.6,.55)): A(lp(flute(nt(x),d,.72),2800),t,-.1,1.3)
S(whoosh(.7,.9,400,2600,.62),15.42,0,1.); [S(fade(bp(R.normal(size=1700),1800,7000)*np.hanning(1700)*.05,.002,.004),15.66+k_*.045,(-1)**k_*.8,.8) for k_ in range(9)] # 花瓣擦过镜头两边
# —— 16–18 樱花 ——
for t,c,d in((15.95,'Am7',.72),(16.65,'Fmaj',.70),(17.33,'G',.70)):
    pad(c,t,d,.60,2000,.14); n=ch(c); A(strings(n[0],d,.9,.08,.3,800),t,0,.5); [A(harp(n[1+k%3]+12*(1+k//3),1.8,.55),t+k*d/9,-.6+.13*k,1.2) for k in range(9)]; [A(shaker(.22),t+k*d/4,.4,.6) for k in range(4)]
for x,t,d in(('E5',15.95,.45),('G5',16.4,.25),('C6',16.65,.5),('A5',17.1,.23),('D6',17.33,.35),('G6',17.68,.5)): A(strings(nt(x),d,.72,.08,.3,2300),t,.2,1.1); A(lp(flute(nt(x),d,.52),2600),t,-.25,1.2)
S(noise(2.3,400,2200,[(0,0),(.1,1.8),(.6,.6),(1.6,1.6),(2.3,0)]),15.85,0,.8); [S(whoosh(.45,.6,350,2200),16.6+k*.30,(-1)**k*.8,.9) for k in range(4)]
S(noise(.95,250,2600,[(0,0),(.6,.95),(.95,0)]),17.40,0,.4) # 山风先到
# —— 18–20.72 雪山：越来越强，然后一下子全停 ——
q=2.36/8; T1=18.0
for b,c in enumerate(['F','G','Am','G/B']):
    n=ch(c); t=T1+b*2*q; v=.7+.16*b; pad(c,t,2*q,.55+.12*b,2000,.08,rl=.25); [A(horn(x,2*q*.96,v*.62),t,P(x),.9) for x in n[1:]]; A(strings(n[0]-12,2*q,1.1,.05,.2,500),t,0,.4); A(drum(.9+.15*b,50),t,0,.8); A(drum(.6+.1*b,66),t+q,.3,.8); A(timp(n[0],1.2,.7+.1*b),t,0,.8)
    for k in range(16): A(spic(n[1+k%3]+12,(.55+.08*b)),t+k*q/8,(-1)**k*.4,.6)
for x,b,d in(('C5',0,1),('G5',1,1),('A5',2,1),('B5',3,1),('C6',4,1),('E6',5,1),('G6',6,2)): A(horn(nt(x)-12,d*q*.97,1.25),T1+b*q,-.2,1.); A(strings(nt(x),d*q*.97,.80,.07,.25,2300),T1+b*q,.2,1.); A(strings(nt(x)+12,d*q*.97,.07,.08,.25,2600),T1+b*q,-.3,1.)
for k in range(26): t=19.3+k*1.04/26; A(timp(nt('G2'),.5,.18+.030*k),t,0,.5)
S(noise(2.85,250,1900,[(0,1.),(.8,1.),(1.2,2.4),(1.9,2.6),(2.5,4.4),(2.79,5.),(2.85,0)]),18.0,0,.2)
# —— 20.45–23.3 天空树（用户 12-27 20:38：这段要有音乐）：出云的重音一停，弦乐和人声就接上；主题还是只唱三个音，最后一个留给握手 ——
for c,t,d,v in(('Fadd',20.44,1.98,.80),('Am7',22.00,1.62,.66)):
    pad(c,t,d,v,2300,.22,rl=.7); n=ch(c); A(strings(n[0]-12,d,1.15,.12,.6,420),t,0,.4); A(strings(n[0],d,.8,.15,.6,900),t,.1,.6); [A(hum(x+12,d,.85,6,.22,.7,2400),t+.03*k,P(k,.7),1.8) for k,x in enumerate(n[1:])]
A(drum(.85,40,1.6),20.46,0,1.2); A(timp(nt('F2'),2.4,.55),20.46,0,1.2)
for k,m in enumerate('F4 A4 C5 G5 A5 C6 E6 G6 A6 C7'.split()): A(harp(nt(m),2.4,.62),20.56+k*.078,-.6+.13*k,1.7)
for x,t,d,v in(('C5',20.80,.72,1.),('G4',21.38,.68,.95),('E5',21.93,1.52,1.1)): A(horn(nt(x),d,v*.95),t,-.2,1.5); A(strings(nt(x)+12,d,v*.75,.10,.4,3600),t,.25,1.5); A(hum(nt(x)+12,d,.8,6,.12,.5,3000),t,0,2.)
for t,m,v in((22.12,'E6',.75),(22.20,'A6',.55),(22.36,'G6',.85),(22.44,'E7',.5)): A(celesta(nt(m),3.,v),t,P(t*9,.5),2.2) # 跟着树心的金光闪两下
for k,m in enumerate('E7 D7 C7 A6 G6 E6 D6 A5'.split()): A(glock(nt(m),1.8,.34),22.72+k*.072,.6-.15*k,2.6) # 叶子飘落
S(whoosh(.62,.9,260,3400),22.86,0,.9)
# —— 23.3–28 温暖：脚步、草、钢琴（一直缺最后一个音）——
S(noise(1.10,500,5200,[(0,0),(.35,1.0),(.8,1.9),(1.04,2.4),(1.10,0)]),19.28,0,.3); [S(whoosh(.42,.55,500,4600),19.42+k*.17,(-1)**k*.85,.5) for k in range(5)] # 穿云：云絮从两边掠过
S(heart(.95),22.06,0,.8); S(fade(noise(3.8,900,2600,[(0,0),(.8,.13),(3.0,.16),(3.8,.05)]),.2,.4),20.5,0,.4)
import json as js_
for t_,k_,d_,x_ in js_.load(open(os.path.join(os.path.dirname(os.path.abspath(edl.__file__)),'steps.json'))):
    X.add(step((1.5 if k_=='jiashuo' else 1.05)*min(1.,(2.0/max(d_,1.3))**(.9 if k_!='jiashuo' else .35)),d_ if k_!='jiashuo' else min(d_,3.)),newt(t_),.75*x_,.45)
for t_,v_ in((22.98,.30),(23.10,.24),(23.27,.42),(23.41,.42),(23.55,.5)): X.add(lp(step(v_,3.),700),newt(t_),.2*(-1)**int(t_*50),.6) # 还在云里就听见脚步
S(whoosh(.5,.30,500,2600),25.75,0,.8,raw=True) # 佑佑吸了一口气，抬手招呼
S(noise(5.8,1200,5200,[(0,0),(.2,.42),(1.2,.22),(5.8,.10)]),23.28,0,.4)
for t,m,v in((23.72,'C5',.80),(24.12,'G4',.72),(24.52,'E5',.86),(25.42,'C5',.70),(25.82,'G4',.66),(26.22,'E5',.82)): A(piano(nt(m),3.4,v),t,.05,1.4)
for t,ms,v in((23.72,'A2 E3 A3',.42),(24.52,'F2 C3 A3',.42),(25.42,'D3 A3 C4',.42),(26.22,'G2 D3 F3',.44)): [A(piano(nt(x),3.2,v),t+.012*k,-.25,1.2) for k,x in enumerate(ms.split())]
pad('Am7',24.45,1.5,.15,1000,.6); pad('Fadd',25.4,.9,.18,1100,.7); pad('Gsus',26.2,.72,.26,1300,.5,rl=.5)
# 26.98 握手：最后一个音
[A(piano(nt(x),4.5,v),26.98,p,1.6) for x,v,p in(('C5',1.05,.05),('C6',.42,.1),('C3',.6,-.2),('G3',.45,-.2),('E4',.45,0))]; A(glock(nt('C7'),3.2,.55),26.98,.2,2.6); A(strings(nt('C5'),1.5,.55,.25,.6,2400),26.98,.1,1.4); pad('C',26.98,1.25,.34,1700,.3,rl=.5); A(harp(nt('G5'),2.2,.35),27.3,-.2,1.6); A(harp(nt('C6'),2.2,.35),27.45,.2,1.6)
# —— 27.45–32 希望：完整主题 ——
T2=27.875; q=(31.53-T2)/12 # 握住以后多停大半秒，镜头和主题一起在 27.875 秒起来
[A(timp(nt('G2'),.45,.16+.045*k),27.38+k*.055,0,.6) for k in range(9)]; pad('Gsus',27.32,.5,.30,2000,.3,rl=.2); A(swell(.75,2.6),27.12,0,1.)
for b,(c1,c2) in enumerate((('C','Am'),('F','C/E'),('Dm7','G'))):
    for h,c in enumerate((c1,c2)):
        t=T2+(b*4+h*2)*q; n=ch(c); pad(c,t,2*q,.66,4200,.05,rl=.35); [A(horn(x,2*q*.95,.55),t,P(x),1.) for x in n[1:]]; A(strings(n[0]-12,2*q,1.05,.04,.25,520),t,0,.4); [A(harp(n[1+k%3]+12*(1+k//3),1.8,.5),t+k*q/3,-.5+.18*k,1.1) for k in range(6)]; A(drum(.95 if h==0 else .7,52),t,0,.8); A(drum(.5,70),t+1.5*q,.3,.8); [A(shaker(.7 if k%2 else .4),t+k*q/2,.4,.5) for k in range(4)]
for x,b,d in(('C5',0,1),('G4',1,1),('E5',2,1.5),('G5',3.5,.5),('A5',4,2),('G5',6,1),('E5',7,1),('F5',8,1),('E5',9,1),('D5',10,1),('B4',11,1)): A(strings(nt(x)+12,d*q*.96,1.15,.04,.25,5600),T2+b*q,.2,1.1); A(strings(nt(x),d*q*.96,1.1,.04,.25,4200),T2+b*q,-.1,1.); A(horn(nt(x),d*q*.96,.9),T2+b*q,-.3,1.1); A(piano(nt(x)+12,2.4,.7),T2+b*q,.05,1.); A(hum(nt(x)+12,d*q,.75,6,.06,.3,3200),T2+b*q,.1,1.5)
A(timp(nt('C3'),2.4,1.),T2,0,.9); [A(timp(nt('G2'),.5,.2+.05*k),T2+10*q+k*.055,0,.6) for k in range(12)]
S(noise(3.,300,2600,[(0,.5),(.9,1.5),(2.,.6),(3.,0)]),27.9,0,.4)
for k,m in enumerate('C6 D6 E6 G6 A6 C7 D7 E7'.split()): A(glock(nt(m),2.,.62),29.42+k*.10,-.7+.2*k,2.) # 八颗光点
t=T2+12*q; pad('C',t,1.0,.62,3600,.05,rl=1.); [A(horn(x,.9,.6),t,P(x),1.1) for x in ch('C')[1:]]; A(strings(nt('C2'),1.,1.,.04,.8,500),t,0,.4); [A(piano(nt(x),2.6,v),t,0,1.4) for x,v in(('C6',.8),('C5',.7),('E5',.5),('C3',.7))]; A(timp(nt('C3'),2.,1.),t,0,1.); A(drum(1.,50),t,0,.9)
for k,m in enumerate('G7 C8 E7 G7 D8'.split()): A(glock(nt(m),2.2,.34),31.52+k*.07+J(.01),.5-.1*k,3.) # 风铃
def fin(m,wetdry=None):
    h=ir(m.room); h/=np.sqrt((h**2).sum(1,keepdims=True)); w=m.w.copy(); y=m.d+m.wet*np.stack([fftconvolve(w[c],h[c])[:m.n] for c in(0,1)]); return y[:,:int(L*SR)]
for x,b,d in(('C5',0,1),('G5',1,1),('A5',2,1),('B5',3,1),('C6',4,1),('E6',5,1),('G6',6,2)): A(strings(nt(x)-12,d*(2.36/8)*.97,.95,.06,.25,1700),18.0+b*(2.36/8),-.1,1.)
for x,t,d in(('E5',15.95,.45),('G5',16.4,.25),('C6',16.65,.5),('A5',17.1,.23),('D6',17.33,.35),('G6',17.68,.5)): A(strings(nt(x)-12,d,.80,.07,.3,1700),t,-.05,1.1)
a,b=fin(M),fin(X); t=np.arange(a.shape[1])/SR
def lim(a,th): # 柔和限幅：提前 4 毫秒把尖峰压到 th
    from scipy.ndimage import minimum_filter1d as mf,uniform_filter1d as uf
    p=np.abs(a).max(0); g=np.minimum(1,th/np.maximum(p,1e-6)); return a*uf(mf(g,int(.010*SR)),int(.008*SR))
SFXG=float(sys.argv[2]) if len(sys.argv)>2 else 1.75; from scipy.ndimage import uniform_filter1d; c=fin(ZR); c=c-.34*np.interp(np.arange(c.shape[1])/SR,[0,14.6,15.4,L],[1,1,0,0])*np.stack([bp(q_,2300,6500) for q_ in c]); c=lim(c,.34); ev=np.sqrt(uniform_filter1d((c**2).sum(0),int(.12*SR))+1e-12); dk=-9.*np.clip((20*np.log10(ev+1e-9)+31)/15,0,1); dk=uniform_filter1d(dk,int(.18*SR)); st_=sum(np.exp(-((t-x_)/w_)**4) for x_,w_ in((23.2,1.4),(26.6,1.0))); dk=np.minimum(dk,-6.0*np.clip(st_,0,1)); DUCK=10**(dk/20) # 实录音效响的时候音乐让位；脚步那两段音乐也轻一点
b=lim(b,.6); mw=np.interp(t,[0,13.2,13.8,19.2,19.5,L],[0,0,1,1,0,0]); y=a-.38*mw*bp(a,190,460) # 14–19 秒：中低频挤，挖掉一点
y=y*DUCK+b*1.35
# 冲破云层：20.72 起所有声音一起断掉（混响也断），留一口空气
BR=19.541; cut=np.interp(t,[0,BR-.10,BR,BR+.15,BR+.50,BR+1.0,BR+1.7],[1,1,.86,.62,.34,.12,.0]); yt=y*cut; y=y*np.where(t<BR,cut,1.) # 只留 10 帧左右的混响尾巴
if True:
    M2=Mix(L,.34,3.0)
# 混响尾巴里 20.72 之前的部分要去掉：重算一遍只含 20.8 秒以后的声音
def tail(m): 
    d=m.d.copy(); w=m.w.copy(); i=int(BR*SR); d[:,:i]=0; w[:,:i]=0; h=ir(m.room); h/=np.sqrt((h**2).sum(1,keepdims=True)); return (d+m.wet*np.stack([fftconvolve(w[c],h[c])[:m.n] for c in(0,1)]))[:,:int(L*SR)]
z=tail(M)*DUCK+lim(tail(X),.6)*1.35; y=np.where(t<BR,y,z+yt*(t<BR+1.7)); y=y+np.stack([hp(q_,45) for q_ in c])*SFXG; os.environ.get('STEMS') and np.savez(os.environ['STEMS'],mus=(a*DUCK).astype(np.float32),syn=(b*1.35).astype(np.float32),rec=(c*SFXG).astype(np.float32),dk=dk.astype(np.float32)); y=hp(y,30)
# 水下那半秒闷住
i0,i1=int(10.60*SR),int(11.0*SR); lo=lp(y,420); g=np.interp(t,[0,9.60,9.86,10.46,10.60,11.05,L],[0,0,1,1,.70,0,0]); y=y*(1-g)+lo*g
gn=np.interp(t,[0,3.35,3.45,8.87,9.27,9.74,9.98,10.5,17.05,19.43,19.541,22.93,23.23,27.33,28.97,L],[1.35,1.35,1.05,1.05,.86,.76,1.0,1.05,1.0,1.05,1.12,1.05,.95,1.0,1.15,1.15]); y=y*gn; y*=.50/np.percentile(np.abs(y),99.7); y=np.tanh(y*1.25)/np.tanh(1.25)*.93; y=y*np.interp(t,[0,.03,31.7,32.2,32.7,33.1,33.4,33.6,L],[0,1,1,.88,.62,.34,.12,0,0]); from scipy.ndimage import minimum_filter1d,uniform_filter1d; pk=np.abs(y).max(0); lg=np.minimum(1,.93/np.maximum(pk,1e-6)); lg=uniform_filter1d(minimum_filter1d(lg,int(.012*SR)),int(.006*SR)); y=y*lg; sf.write(sys.argv[1],y[:,:int(33.9*SR)].T,SR,subtype='PCM_16')
for p,q_ in((0,3.4),(3.4,6.3),(6.3,9.7),(9.8,10.5),(10.5,12.6),(12.6,15.2),(15.2,17.3),(17.3,20.1),(20.2,22),(22,23.7),(23.7,28),(28,29.6),(29.7,34.2)): s_=y[:,int(p*SR):int(q_*SR)]; print(p,q_,'%.1f dB 峰 %.2f'%(20*np.log10(np.sqrt((s_**2).mean())+1e-9),np.abs(s_).max()))
