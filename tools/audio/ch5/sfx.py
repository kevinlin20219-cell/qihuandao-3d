"""第五章音效和环境声，全部算式合成。用法：python3 sfx.py 输出目录 → 每个 wav（24kHz 单声道）。石琴 stone 录的是 A4（440Hz），竹管 pipe 录的是 A3（220Hz），程序按频率变速播放。"""
import sys, os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../ch3'))
from synth import *
from scipy.signal import resample_poly
import soundfile as sf
OUT=24000; S={}
def put(name,x,peak=.7): x=np.asarray(x,float); S[name]=x*(peak/max(1e-6,np.abs(x).max()))
def lay(d,*parts):
    y=np.zeros(int(d*SR))
    for at,x in parts: i=int(at*SR); x=x[:max(0,len(y)-i)]; y[i:i+len(x)]+=x
    return fade(y,.0008,.05)
def room(x,d=1.2,w=.25,seed=5): h=ir(d,seed,4200)[0]; h/=np.sqrt((h**2).sum()); q=np.concatenate([x,np.zeros(int(d*.8*SR))]); return fade(q+w*fftconvolve(q,h)[:len(q)],.0008,.1)
nz=lambda d: R.normal(size=int(d*SR)); ex=lambda d,k: np.exp(-T(d)*k)
def sweep(f0,f1,d,k=1.): t=T(d); f=f0*(f1/f0)**((t/d)**k); return np.sin(2*np.pi*np.cumsum(f)/SR)
def modes(fs,d,ks,am): t=T(d); return sum(a*np.sin(2*np.pi*f*t+i)*np.exp(-t*k) for i,(f,k,a) in enumerate(zip(fs,ks,am)))
def knock(f,d=.22,k=26): return modes([f,f*1.62,f*2.7],d,[k,k*1.5,k*2.4],[1,.5,.28])+lp(nz(d),1600)*ex(d,90)*.5
bub=lambda f,d=.09: sweep(f,f*1.9,d,1.3)*np.sin(np.pi*T(d)/d)**.8
# 玻璃风铃：几个靠得很近的泛音一起响，会轻轻「嗡嗡」地颤
def furin(f=1980): return modes([f,f*1.004,f*2.32,f*2.33,f*4.1,f*6.2],2.6,[1.5,1.7,2.6,2.9,6,12],[1,.8,.5,.4,.22,.10])
put('bell',room(lay(3.2,(0,furin()),(0,hp(nz(.02),5000)*ex(.02,260)*.8),(.21,furin(2010)*.34),(.52,furin(1965)*.16)),1.8,.35),.6)
put('stone',room(lay(2.2,(0,modes([440,441.2,1187,2266,3650],2.,[2.4,2.8,7,15,28],[1,.4,.34,.18,.10])),(0,bp(nz(.02),1200,5200)*ex(.02,200)*1.1)),1.2,.22),.7)
def pipe(f=220,d=1.5):
    t=T(d+.3); e=np.minimum(1,t/.10)**1.3*np.where(t>d,np.exp(-(t-d)*13),1); w=1-.05*np.exp(-t*16)+.0035*np.sin(2*np.pi*4.6*t)*np.clip((t-.4)/.5,0,1); ph=2*np.pi*np.cumsum(f*w)/SR; n=nz(d+.3)
    return (np.sin(ph)+.16*np.sin(2*ph)+.24*np.sin(3*ph+.3)+.05*np.sin(5*ph)+bp(n,f*.9,f*3.2)*.34+bp(n,1500,5200)*.10+bp(nz(d+.3),f*2,3600)*np.exp(-t*26)*.7)*e
put('pipe',room(pipe(),1.6,.30),.6)
put('drum',room(lay(1.6,(0,sweep(128,58,.5,.5)*ex(.5,3.2)*1.1),(0,sweep(58,52,1.4)*ex(1.4,3.4)*.8),(0,modes([196,262,331],.5,[11,14,18],[.4,.26,.16])),(0,lp(nz(.09),1500)*ex(.09,55)*.9)),1.3,.24),.9)
put('drum_s',room(lay(.8,(0,sweep(240,150,.25,.5)*ex(.25,9)),(0,modes([318,455,590],.3,[16,20,26],[.5,.3,.2])),(0,bp(nz(.05),500,3500)*ex(.05,80)*.7)),.8,.18),.75)
put('mute',lay(.25,(0,sweep(210,150,.12)*ex(.12,30)),(0,lp(nz(.06),1200)*ex(.06,70)*.8)),.5)
put('belly',lay(.4,(0,sweep(205,98,.26,.6)*ex(.26,11)),(0,sweep(420,210,.09)*ex(.09,36)*.35),(0,lp(nz(.05),900)*ex(.05,60)*.4)),.65)
t=T(2.7); sn=np.zeros(len(t)); a=np.clip(t/1.05,0,1)*np.where(t>1.05,np.exp(-(t-1.05)*9),1); buzz=np.abs(np.sin(np.pi*24*t))**6; sn+=lp(np.sign(np.sin(2*np.pi*70*t))*(.35+.65*buzz),420)*a*.9+bp(nz(2.7),180,900)*a*(.3+.7*buzz)*.55; b=np.exp(-((t-1.95)/.34)**2); sn+=bp(nz(2.7),500,2400)*b*.35+np.sin(2*np.pi*np.cumsum(np.interp(t,[1.5,2.4],[620,430]))/SR)*b*.10; put('snore',sn,.45)
t=T(1.7); f=np.interp(t,[0,.45,1.,1.7],[210,330,250,140]); ph=2*np.pi*np.cumsum(f)/SR; put('yawn',bp((np.sin(ph)+.6*np.sin(2*ph)+.4*np.sin(3*ph)+.2*np.sin(4*ph)),160,1500)*np.sin(np.pi*t/1.7)**.8+bp(nz(1.7),500,2200)*np.sin(np.pi*t/1.7)**1.6*.16,.5)
t=T(2.3); g=nz(2.3); y=sum(bp(g,lo,hi)*np.interp(t,[0,c,2.3],[0,1,0])**1.4*v for lo,hi,c,v in((180,520,.7,1.),(500,1500,.95,.7),(1500,5200,1.2,.35))); put('gust',y,.7)
put('leaves',lay(1.3,*[(k*.17+R.uniform(0,.05),hp(nz(.32),2600)*np.abs(lp(nz(.32),38))*np.sin(np.pi*T(.32)/.32)*R.uniform(.6,1)*3) for k in range(6)]),.35)
put('knock',room(lay(.3,(0,knock(240,.2,24))),.6,.2),.7); put('peck',lay(.6,*[(k*.072,knock(900+20*k,.05,70)*(1-.08*k)) for k in range(7)]),.4)
put('kick',lay(.32,(0,sweep(170,62,.22)*ex(.22,17)),(0,bp(nz(.05),500,3200)*ex(.05,75)*.55),(0,sweep(420,240,.07)*ex(.07,50)*.35)),.75)
spl=bp(nz(.9),350,5200)*(ex(.9,7)*.9+np.exp(-((T(.9)-.16)/.07)**2)*.5); put('splash',lay(1.15,(0,spl),(0,sweep(230,80,.2)*ex(.2,16)*.9),(.3,bub(420,.08)*.5),(.42,bub(560,.07)*.4),(.56,bub(480,.07)*.3)),.6)
put('glint',room(lay(.9,*[(k*.06,glock(m,.8,.8)) for k,m in enumerate((88,93,97,100))]),.9,.35),.45)
put('good',room(lay(1.2,*[(k*.09,pluck(m,1.1,.9,.6,.997)) for k,m in enumerate((74,76,79,83))],(.27,glock(95,.9,.35))),1.,.28),.6)
put('soft',lay(.6,(0,pluck(67,.5,.7,.25,.99)),(.12,pluck(64,.5,.6,.25,.99))),.45)
put('bloom',room(lay(2.4,*[(k*.11+R.uniform(0,.03),pluck(m,1.6,.55,.55,.997)) for k,m in enumerate((67,69,71,74,76,79,81,83,86,88))],(0,hp(nz(2.),4500)*np.sin(np.pi*T(2.)/2.)**2*.035)),1.8,.45),.6)
t=T(1.5); cr=np.sin(2*np.pi*np.cumsum(92+34*np.sin(np.pi*t/1.5)+7*np.sin(2*np.pi*9*t))/SR); put('door',lay(2.,(0,bp(np.sign(cr)*np.abs(cr)**.4,300,2100)*np.sin(np.pi*t/1.5)**.7*.5),(0,knock(190,.2,24)*.8),(1.48,knock(150,.3,18))),.5)
put('page',lay(.7,(0,bp(nz(.24),900,5200)*np.abs(lp(nz(.24),50))*2.6*ex(.24,7)),(.18,bp(nz(.34),700,4200)*np.abs(lp(nz(.34),36))*3*ex(.34,7))),.45)
for i in range(3):
    put(f'step_g_{i+1}',lay(.2,(0,bp(nz(.13),900,5200)*np.abs(lp(nz(.13),90))*2.4*ex(.13,20)),(0,lp(nz(.06),420)*ex(.06,50)*1.1)),.42)
    put(f'step_d_{i+1}',lay(.2,(0,bp(nz(.09),500,2800)*ex(.09,42)*.6),(.012,lp(nz(.07),340)*ex(.07,46)*1.5)),.45)
    put(f'step_w_{i+1}',lay(.22,(0,knock(150+R.uniform(-14,14),.14,40)),(0,bp(nz(.05),700,2600)*ex(.05,80)*.25)),.42)
# 黄莺：「ホー……ホケキョ」一声长长的、平平的，再三个快快的
def ho(d,f0=1720): t=T(d); return np.sin(2*np.pi*np.cumsum(np.full(len(t),f0)*(1+.001*np.sin(2*np.pi*6*t)))/SR)*np.sin(np.pi*np.minimum(1,t/(d*1.1)))**1.3*np.interp(t,[0,d*.7,d],[.25,1,.7])
uk=lay(2.1,(0,ho(.95)*.6),(1.02,sweep(1900,3500,.10)*np.sin(np.pi*T(.10)/.10)*.9),(1.15,sweep(3700,2500,.13)*np.sin(np.pi*T(.13)/.13)),(1.31,sweep(2300,4100,.10)*np.sin(np.pi*T(.10)/.10)),(1.42,sweep(4100,2300,.20)*np.sin(np.pi*T(.20)/.20)*.9)); put('uguisu',room(uk,1.8,.6),.4)
for i,seq_ in enumerate((((0,3200,4300,.07),(.12,3300,4500,.07),(.24,3200,4300,.07)),((0,5200,3800,.10),(.16,5000,3700,.12)),((0,2700,3300,.05),(.08,3300,2700,.05),(.16,2700,3300,.05),(.24,3300,2700,.05),(.32,2800,3600,.09))),1): put(f'bird_{i}',room(lay(.7,*[(a,sweep(f0,f1,d)*np.sin(np.pi*T(d)/d)**1.2) for a,f0,f1,d in seq_]),1.4,.5),.28)
# 环境声（12 秒，头尾接得上）
def loop(f,d=12.,x=1.5): y=f(d+x); n=int(d*SR); k=int(x*SR); w=np.linspace(0,1,k); o=y[:n].copy(); o[:k]=o[:k]*np.sqrt(w)+y[n:n+k]*np.sqrt(1-w); return o
slow=lambda d,f: np.clip(lp(nz(d),f)/ (lp(nz(3.),f).std()+1e-9)*.28+.62,.12,1.25)
put('amb_wind',loop(lambda d: bp(nz(d),160,700)*slow(d,.35)*.8+bp(nz(d),2400,7000)*slow(d,.5)**2*.16),.32)
put('amb_lake',loop(lambda d: lp(nz(d),900)*slow(d,.7)*.5+sum((lambda y,a,b: (y.__setitem__(slice(a,a+len(b)),y[a:a+len(b)]+b),y)[1])(np.zeros(int(d*SR)),int(R.uniform(.2,d-.4)*SR),bub(R.uniform(260,700),R.uniform(.05,.12))*R.uniform(.1,.35)) for _ in range(26))),.32)
put('amb_bamboo',loop(lambda d: hp(nz(d),2200)*slow(d,.6)**2*.20+bp(nz(d),200,900)*slow(d,.4)*.25+sum((lambda y,a,b: (y.__setitem__(slice(a,a+len(b)),y[a:a+len(b)]+b),y)[1])(np.zeros(int(d*SR)),int(R.uniform(.2,d-.6)*SR),knock(R.uniform(300,520),.2,30)*R.uniform(.05,.22)) for _ in range(9))),.30)
# 支线：叶笛（薄叶片抖起来的「吱——」，录的是 A5 = 880Hz）、宝宝的「咕？」。加在最后，前面的随机数不变
def flute(f=880,d=.62): t=T(d); w=f*(1+.035*np.exp(-t*30)+.010*np.sin(2*np.pi*6.2*t)*np.clip(t/.2,0,1)); ph=np.cumsum(w)/SR; saw=2*(ph%1)-1; buzz=.72+.28*np.sin(2*np.pi*97*t); e=np.minimum(1,t/.035)*np.where(t>.42,np.exp(-(t-.42)*16),1); return (bp(saw,700,5200)*.8+np.sin(2*np.pi*ph)*.35)*buzz*e+bp(nz(d),2500,8000)*.10*e
put('flute',room(flute(),.9,.20),.5)
put('squeak',room(lay(.55,(0,sweep(360,640,.16,.8)*np.sin(np.pi*T(.16)/.16)**.7),(.20,sweep(520,900,.20,1.4)*np.sin(np.pi*T(.20)/.20)**.8*.9),(0,sweep(720,1280,.16,.8)*np.sin(np.pi*T(.16)/.16)*.18)),.5,.16),.5)
O=sys.argv[1]; os.makedirs(O,exist_ok=True); tot=0
for k,x in S.items(): y=resample_poly(x,80,147); sf.write(f'{O}/{k}.wav',np.clip(y,-1,1).astype('f4'),OUT,subtype='PCM_16'); tot+=len(y)
print(len(S),'个',round(tot/OUT,1),'秒',round(tot*2/1e6,2),'MB')
