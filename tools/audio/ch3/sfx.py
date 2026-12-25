"""第三章音效和环境声，全部算式合成。用法：python3 sfx.py 输出目录 → 每个 wav（24kHz 单声道）+ 试听用的拼接。"""
import sys, os
from synth import *
from scipy.signal import resample_poly
import soundfile as sf
OUT=24000; S={}
def put(name,x,peak=.7): x=np.asarray(x,float); x=x-0; S[name]=(x*(peak/max(1e-6,np.abs(x).max())))
def lay(d,*parts):
    y=np.zeros(int(d*SR))
    for at,x in parts: i=int(at*SR); x=x[:max(0,len(y)-i)]; y[i:i+len(x)]+=x
    return fade(y,.0008,.05)
def room(x,d=1.2,w=.25,seed=5): h=ir(d,seed,4200)[0]; h/=np.sqrt((h**2).sum()); return np.concatenate([x,np.zeros(int(d*.8*SR))])+w*fftconvolve(np.concatenate([x,np.zeros(int(d*.8*SR))]),h)[:len(x)+int(d*.8*SR)]
nz=lambda d: R.normal(size=int(d*SR)); ex=lambda d,k: np.exp(-T(d)*k)
def sweep(f0,f1,d,k=1.): t=T(d); f=f0*(f1/f0)**((t/d)**k); return np.sin(2*np.pi*np.cumsum(f)/SR)
def modes(fs,d,ks,am): t=T(d); return sum(a*np.sin(2*np.pi*f*t+i)*np.exp(-t*k) for i,(f,k,a) in enumerate(zip(fs,ks,am)))
def knock(f,d=.22,k=26): return modes([f,f*1.62,f*2.7],d,[k,k*1.5,k*2.4],[1,.5,.28])+lp(nz(d),1600)*ex(d,90)*.5
bub=lambda f,d=.09: sweep(f,f*1.9,d,1.3)*np.sin(np.pi*T(d)/d)**.8
PEN=[74,76,78,81,83,86,88,90,93,95]
# 捡、提灯
put('pick',lay(.7,(0,celesta(81,.6)),(.08,celesta(86,.6)),(0,bp(nz(.09),900,3800)*ex(.09,40)*.10)),.55)
for i,m in enumerate((81,85,88),1): put(f'fly_{i}',room(lay(.9,(0,glock(m,.8)),(.07,glock(m+12,.8,.6)),(.0,hp(nz(.25),6000)*ex(.25,14)*.03)),.9,.35),.5)
put('lantern',room(lay(1.6,*[(k*.085,glock(m,1.4,.8)) for k,m in enumerate((74,78,81,86))],(0,strings(62,.8,1.6,.25,.6))),1.4,.4),.6)
put('paper',lay(.5,(0,bp(nz(.16),1800,7500)*np.abs(lp(nz(.16),60))*2.2*ex(.16,9)),(.13,bp(nz(.2),1500,6500)*np.abs(lp(nz(.2),45))*2.6*ex(.2,10))),.42)
# 足球、金属盖
put('kick',lay(.32,(0,sweep(170,62,.22)*ex(.22,17)),(0,bp(nz(.05),500,3200)*ex(.05,75)*.55),(0,sweep(420,240,.07)*ex(.07,50)*.35)),.75)
put('bounce',lay(.24,(0,sweep(210,105,.16)*ex(.16,24)),(0,lp(nz(.03),1800)*ex(.03,120)*.4)),.55)
put('clang',room(modes([523,1187,1741,2630,3920],1.1,[4.5,6,8,11,16],[1,.8,.55,.35,.2])+np.pad(hp(nz(.04),2500)*ex(.04,90)*.9,(0,int(1.1*SR)-int(.04*SR))),.8,.25),.6)
put('metal',lay(.6,(0,modes([880,2210,3480],.5,[13,17,24],[1,.5,.3])),(.11,modes([990,2430,3700],.45,[13,17,24],[.8,.45,.3]))),.5)
# 水泵、浮叶、水
gu=lp(nz(.42),900)*np.sin(np.pi*np.minimum(1,T(.42)/.42))**1.4
put('pump',lay(.62,(0,sweep(620,470,.16)*np.sin(np.pi*T(.16)/.16)*.16+sweep(1240,950,.16)*np.sin(np.pi*T(.16)/.16)*.06),(.12,gu*.55),(.2,bub(210,.1)*.5),(.31,bub(260,.09)*.4),(.40,bub(190,.11)*.35)),.55)
for i in range(6): put(f'leafup_{i+1}',lay(.8,(0,bub(240+i*22,.12)*.7),(.07,bub(330+i*26,.09)*.45),(.05,celesta(PEN[i],.7,.9)),(0,lp(nz(.4),1100)*np.sin(np.pi*T(.4)/.4)*.10)),.5)
spl=bp(nz(.9),350,5200)*(ex(.9,7)*.9+np.exp(-((T(.9)-.16)/.07)**2)*.5)
put('splash',lay(1.15,(0,spl),(0,sweep(230,80,.2)*ex(.2,16)*.9),(.3,bub(420,.08)*.5),(.42,bub(560,.07)*.4),(.56,bub(480,.07)*.3)),.7)
put('wave',lay(1.9,(0,lp(nz(1.9),1500)*np.sin(np.pi*T(1.9)/1.9)**1.6),(.5,bp(nz(1.),1800,5200)*np.sin(np.pi*T(1.)/1.)**2*.35),(.3,sweep(95,55,.9)*np.sin(np.pi*T(.9)/.9)*.6)),.6)
put('oar',lay(.85,(0,knock(290,.12,60)*.25),(.06,bp(nz(.6),300,3000)*np.sin(np.pi*T(.6)/.6)**1.8*.8),(.34,bub(360,.07)*.35),(.46,bub(300,.08)*.3)),.5)
put('reed',lay(.8,(0,hp(nz(.6),2600)*np.abs(lp(nz(.6),24))*3.4*np.sin(np.pi*T(.6)/.6)),(0,knock(170,.2,24)*.8)),.6)
# 木头、绳子、棘轮、齿轮
put('hook',lay(.5,(0,modes([1320,2850,4300],.35,[20,26,34],[1,.6,.3])),(.09,knock(420,.2,34)*.8)),.55)
t=T(.62); cr=np.sin(2*np.pi*np.cumsum(118+40*np.sin(np.pi*t/.62)+6*np.sin(2*np.pi*13*t))/SR); put('creak',lay(.75,(0,bp(np.sign(cr)*np.abs(cr)**.4,350,2300)*np.sin(np.pi*t/.62)**.7)),.38)
put('ratchet',lay(.2,(0,modes([1750,3150],.1,[60,80],[1,.6])),(.045,knock(640,.12,55)*.7)),.42)
put('fix',room(lay(.9,(0,knock(300,.25,22)),(.11,modes([700,1650],.3,[16,22],[.8,.4])),(.24,celesta(81,.6,.9)),(.34,celesta(86,.6,.9))),.8,.2),.6)
put('wood',lay(.3,(0,knock(250,.26,24))),.6)
put('gear',lay(1.1,*[(k*.12,knock(180+18*(k%3),.2,30)*(.9-.05*k)) for k in range(7)],(0,lp(nz(1.0),260)*np.sin(np.pi*T(1.)/1.)*.9)),.6)
put('rumble',lay(1.5,(0,lp(nz(1.5),170)*np.sin(np.pi*T(1.5)/1.5)**.8*1.6),(1.1,knock(110,.35,14)*1.1)),.6)
put('unlock',room(lay(1.7,(0,lp(nz(1.3),200)*np.sin(np.pi*T(1.3)/1.3)*1.1),(.9,knock(130,.4,12)),(1.0,celesta(76,.7)),(1.12,celesta(80,.7)),(1.24,celesta(83,.7))),1.2,.3),.65)
put('stone',lay(1.,(0,bp(nz(.55),180,1300)*np.abs(lp(nz(.55),30))*3.*np.sin(np.pi*T(.55)/.55)),(.52,knock(140,.4,16)*1.1)),.6)
# 界面和提示
put('tick',lay(.12,(0,modes([1500,2900],.1,[55,80],[1,.35]))),.36)
put('eye',lay(.4,(0,celesta(83,.35,.8)),(.07,celesta(90,.35,.7))),.4)
put('try',lay(.45,(0,pluck(69,.4,1.,.4,.985)),(.06,pluck(76,.38,.8,.4,.985))),.45)
put('beep',lay(.3,(0,modes([587,1174],.28,[9,14],[1,.25])*np.minimum(1,T(.28)/.005))),.5)
put('go',lay(.6,(0,modes([880,1760,2640],.55,[5.5,8,12],[1,.3,.1])*np.minimum(1,T(.55)/.005))),.55)
put('ok',lay(.9,(0,celesta(78,.8)),(.10,celesta(81,.8)),(.20,celesta(86,.7))),.55)
put('soft',lay(.9,(0,clar(66,.22,1.)),(.24,clar(62,.38,.9))),.26)
put('win',room(lay(1.5,*[(k*.10,celesta(m,1.1)) for k,m in enumerate((74,78,81,86,90))],(.4,strings(74,.5,1.4,.15,.5)),(.4,strings(66,.5,1.4,.15,.5))),1.3,.35),.65)
for i,m in enumerate((69,74,78),1): put(f'lamp_{i}',room(lay(1.3,(0,modes([hz(m),hz(m)*2,hz(m)*3.01],1.2,[2.6,4,7],[1,.4,.2])),(0,bp(nz(.3),400,2500)*np.sin(np.pi*T(.3)/.3)*.12),(.08,glock(m+12,1.1,1.6))),1.4,.35),.65)
for i,m in enumerate((74,76,78,81,83,86),1): put(f'slamp_{i}',room(lay(1.1,(0,bp(nz(.18),600,3000)*ex(.18,18)*.12),(.05,celesta(m,1.,1.)),(.12,glock(m+12,.9,.5))),1.2,.35),.55)
for i,m in enumerate((74,76,78,79,81,83,85,86),1): put(f'star_{i}',lay(.6,(0,glock(m,.55,1.)),(.05,glock(m+7,.5,.6))),.5)
put('shard',room(lay(1.6,*[(k*.06,glock(m,1.3,.8)) for k,m in enumerate((86,90,93,98))],(.24,celesta(74,1.2,1.))),1.6,.45),.6)
put('race_open',lay(1.0,*[(k*.12,pizz(m,.4,1.)) for k,m in enumerate((62,66,69,74))],(.48,glock(86,.5,.8))),.55)
put('leafhit',lay(.9,(0,hp(nz(.7),2200)*np.abs(lp(nz(.7),20))*3.2*ex(.7,4)),(0,sweep(190,100,.15)*ex(.15,22)*.8)),.6)
# 湖灵、大鱼、星光路、结尾
def call(f0,f1,f2,d): t=T(d); f=np.interp(t/d,[0,.35,.7,1],[f0,f1,f1*.96,f2])*(1+.006*np.sin(2*np.pi*4.3*t)); p=2*np.pi*np.cumsum(f)/SR; return (np.sin(p)+.35*np.sin(2*p)+.12*np.sin(3*p))*np.sin(np.pi*t/d)**.6
put('whale',room(lay(2.6,(0,call(110,196,130,1.5)),(1.05,call(147,220,165,1.3)*.6)),2.4,.7),.6)
put('deep',room(lay(2.8,(0,call(82,98,73,2.0)*.9),(.4,lp(nz(2.),240)*np.sin(np.pi*T(2.)/2.)*.7),*[(1.0+k*.17,bub(300+60*(k%4),.08)*.25) for k in range(7)]),2.4,.6),.6)
put('spirit',room(lay(3.2,*[(k*.16,glock(m,2.2,.7)) for k,m in enumerate((74,78,81,85,86,90,93))],(0,strings(62,2.2,1.6,.9,.9)),(0,strings(69,2.2,1.6,.9,.9)),(.9,strings(78,1.4,1.4,.6,.8))),2.6,.6),.6)
put('road',room(lay(3.4,*[(k*.11,celesta(m,1.6,.6+.03*k)) for k,m in enumerate((62,66,69,74,78,81,86,90,93,98))],(0,swell(1.3,1.6)),(1.1,strings(74,1.5,1.4,.3,.8)),(1.1,strings(66,1.5,1.4,.3,.8)),(1.1,timp(38,1.6,.7))),2.4,.5),.65)
put('leaf',room(lay(2.2,*[(k*.09,celesta(m,1.6,.9)) for k,m in enumerate((69,74,78,81))],(.36,glock(93,1.6,.8)),(.2,strings(74,1.1,1.8,.3,.7)),(.2,strings(78,1.1,1.6,.3,.7))),1.8,.45),.62)
put('finish',room(lay(3.6,*[(a,celesta(m,1.8,1.)) for a,m in((0,69),(.18,74),(.36,78),(.54,81),(.90,79),(1.08,81),(1.26,86))],*[(1.26,strings(m,1.6,1.7,.2,.9)) for m in(62,66,69,74,78)],(1.26,timp(38,2.,.8)),(1.26,glock(98,2.,.6))),2.4,.45),.7)
# 脚步
put('step_g',lay(.2,(0,bp(nz(.13),800,4200)*np.abs(lp(nz(.13),70))*3*ex(.13,18)),(0,sweep(110,70,.06)*ex(.06,40)*.35)),.34)
put('step_w',lay(.18,(0,knock(205,.15,38)),(0,lp(nz(.04),2600)*ex(.04,80)*.2)),.40); put('step_s',room(lay(.13,(0,knock(330,.09,62)*.8),(0,bp(nz(.05),1500,5000)*ex(.05,75)*.35)),.7,.22),.36)
# 环境声：头尾叠在一起，循环没有接缝
def loopify(x,d,c=1.2): n=int(d*SR); k=int(c*SR); x=x[:n+k].copy(); w=np.sqrt(np.linspace(0,1,k)); x[:k]=x[:k]*w+x[n:n+k]*w[::-1]; return x[:n]
D=9.0; L=D+1.6
def crick(f,rate,phase,n): 
    y=np.zeros(int(L*SR)); at=phase
    while at<L-.4:
        for k in range(n):
            d=.028; g=np.sin(2*np.pi*f*T(d))*np.sin(np.pi*T(d)/d)**1.5; i=int((at+k*.047)*SR); y[i:i+len(g)]+=g*(.6+.4*np.sin(np.pi*k/max(1,n-1)))
        at+=rate*R.uniform(.85,1.2)
    return y
slow=lambda f,a=1.: 1+a*np.clip(lp(nz(L),f)*np.sqrt(SR/f)*.7,-.8,1.4)
put('amb_night',loopify(crick(4150,1.15,.2,4)*.30+crick(3620,1.7,.8,3)*.20+crick(4700,2.6,1.3,5)*.10+lp(nz(L),700)*slow(.4,.5)*.22+hp(nz(L),5000)*.012,D),.30)
lap=np.zeros(int(L*SR)); at=.1
while at<L-1.6: g=bp(nz(1.3),260,1900)*np.sin(np.pi*T(1.3)/1.3)**2.2*R.uniform(.5,1); i=int(at*SR); lap[i:i+len(g)]+=g; at+=R.uniform(.75,1.5)
for _ in range(16): g=bub(R.uniform(320,800),R.uniform(.05,.1))*R.uniform(.08,.3); i=int(R.uniform(0,L-.3)*SR); lap[i:i+len(g)]+=g
put('amb_lake',loopify(lap+lp(nz(L),420)*slow(.5,.4)*.5,D),.42)
fire=lp(nz(L),380)*slow(2.2,.6)*.55+bp(nz(L),900,3000)*slow(3.,.8)*.03
for _ in range(int(L*7)): d=R.uniform(.004,.02); g=hp(nz(d+.01),1500)*np.exp(-T(d+.01)/(d*.35))*R.uniform(.1,1.)**2*.9; i=int(R.uniform(0,L-.1)*SR); fire[i:i+len(g)]+=g
put('amb_fire',loopify(fire,D),.5)
tw=lp(nz(L),180)*1.1+bp(nz(L),300,520)*slow(.3,.8)*.10
for k in range(int(L)+1):
    for q,(a,f) in enumerate(((0,300),(.5,235))): g=knock(f,.16,44)*.16; i=int((k+a)*SR); g=g[:max(0,len(tw)-i)]; tw[i:i+len(g)]+=g
put('amb_tower',loopify(room(tw,1.6,.3)[:len(tw)],D,1.0),.34)
if __name__=='__main__':
    O=sys.argv[1]; os.makedirs(O,exist_ok=True); tot=0
    for k,x in S.items():
        y=resample_poly(x,80,147); 
        if not k.startswith('amb_'):
            e=np.abs(y)>.0022; n=len(y)-int(np.argmax(e[::-1])) if e.any() else len(y); y=fade(np.concatenate([y[:n]]),0.0002,.03) if n>800 else y
        tot+=len(y); sf.write(f'{O}/{k}.wav',np.clip(y,-.99,.99),OUT,subtype='PCM_16')
    print(len(S),'个',round(tot/OUT,1),'秒',round(tot*2/1e6,2),'MB')
