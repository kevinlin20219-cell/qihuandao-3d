"""第四章音效和环境声，全部算式合成（乐器借用 ../ch3/synth.py 和本目录 music.py）。用法：python3 sfx.py 输出目录"""
import sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from music import *
from scipy.signal import resample_poly
OUT=24000; S={}
def put(name,x,peak=.7): x=np.asarray(x,float); S[name]=x*(peak/max(1e-6,np.abs(x).max()))
def lay(d,*parts):
    y=np.zeros(int(d*SR))
    for at,x in parts: i=int(at*SR); x=x[:max(0,len(y)-i)]; y[i:i+len(x)]+=x
    return fade(y,.0008,.05)
def room(x,d=1.2,w=.25,seed=5): h=ir(d,seed,4200)[0]; h/=np.sqrt((h**2).sum()); z=np.concatenate([x,np.zeros(int(d*.8*SR))]); return z+w*fftconvolve(z,h)[:len(z)]
nz=lambda d:R.normal(size=int(d*SR)); ex=lambda d,k:np.exp(-T(d)*k); hump=lambda d,p=1.:np.sin(np.pi*T(d)/d)**p
def sweep(f0,f1,d,k=1.): t=T(d); f=f0*(f1/f0)**((t/d)**k); return np.sin(2*np.pi*np.cumsum(f)/SR)
def modes(fs,d,ks,am): t=T(d); return sum(a*np.sin(2*np.pi*f*t+i)*np.exp(-t*k) for i,(f,k,a) in enumerate(zip(fs,ks,am)))
def knock(f,d=.22,k=26): return modes([f,f*1.62,f*2.7],d,[k,k*1.5,k*2.4],[1,.5,.28])+lp(nz(d),1600)*ex(d,90)*.5
bub=lambda f,d=.09: sweep(f,f*1.9,d,1.3)*hump(d,.8)
def rustle(d,lo=1600,hi=7000,r=45): return bp(nz(d),lo,hi)*np.abs(lp(nz(d),r))*3*hump(d,.7)
# ---- 收集、界面 ----
put('pick',lay(.8,(0,marimba(77,.7)),(.08,marimba(84,.7)),(.16,kalimba(89,.6)),(0,rustle(.1)*.12)),.55)
put('page',rustle(.32,1500,7500,60),.36); put('tick',lay(.12,(0,modes([1500,2900],.1,[55,80],[1,.35]))),.34); put('open',lay(.4,(0,rustle(.2)*.4),(.05,marimba(72,.35,.6))),.36)
put('soft',lay(.9,(0,clar(65,.22,1.)),(.24,clar(60,.38,.9))),.26); put('right',lay(.9,(0,marimba(77,.7)),(.09,marimba(81,.7)),(.18,marimba(84,.8)),(.18,glock(96,.8,.4))),.52)
put('ok',lay(.9,(0,marimba(72,.8)),(.10,marimba(77,.8)),(.20,marimba(84,.7))),.55); put('beep',lay(.3,(0,modes([698,1396],.28,[9,14],[1,.25])*np.minimum(1,T(.28)/.005))),.45); put('go',lay(.6,(0,modes([1046,2093],.55,[5.5,8],[1,.3])*np.minimum(1,T(.55)/.005))),.5)
put('win',room(lay(1.6,*[(k*.09,marimba(m,1.1)) for k,m in enumerate((65,69,72,77,81,84))],(.5,glock(96,1.,.6)),(.45,strings(77,.6,1.4,.15,.5)),(.45,strings(69,.6,1.4,.15,.5))),1.3,.35),.65)
put('shard',room(lay(1.6,*[(k*.06,glock(m,1.3,.8)) for k,m in enumerate((84,89,93,96))],(.24,celesta(77,1.2,1.))),1.6,.45),.6)
# ---- 门口、足球、喷嚏 ----
put('kick',lay(.32,(0,sweep(170,62,.22)*ex(.22,17)),(0,bp(nz(.05),500,3200)*ex(.05,75)*.55),(0,sweep(420,240,.07)*ex(.07,50)*.35)),.72)
put('bounce',lay(.24,(0,sweep(210,105,.16)*ex(.16,24)),(0,lp(nz(.03),1800)*ex(.03,120)*.4)),.5)
put('clang',room(modes([523,1187,1741,2630,3920],1.1,[4.5,6,8,11,16],[1,.8,.55,.35,.2])+np.pad(hp(nz(.04),2500)*ex(.04,90)*.9,(0,int(1.1*SR)-int(.04*SR))),.8,.25),.55)
def sneeze(f,k): # 吸一口气——阿嚏！噗地喷出来，花粉叮叮当当
    a=.34; ph=2*np.pi*np.cumsum(f*(1.1-.35*np.minimum(1,T(.16)/.16)))/SR
    return room(lay(1.5,(0,bp(nz(a),700,2600)*(T(a)/a)**1.8*.35),(a,sum(np.sin(h*ph)/h for h in(1,2,3,4,5))*hump(.16,.6)*.55),(a+.05,bp(nz(.42),1300,6800)*ex(.42,9)*1.3),(a+.05,sweep(190,70,.25)*ex(.25,12)*.9),*[(a+.16+j*.07,glock(84+[0,5,9,12,7][j],.6,.35)) for j in range(5)]),.9,.25)
for i,f in enumerate((300,350,410),1): put(f'sneeze_{i}',sneeze(f,i),.72)
put('puff',lay(.6,(0,bp(nz(.3),900,5200)*ex(.3,14)),(.02,sweep(240,120,.14)*ex(.14,20)*.6)),.42)
t=T(.9); cr=np.sin(2*np.pi*np.cumsum(96+46*np.sin(np.pi*t/.9)+7*np.sin(2*np.pi*11*t))/SR); put('door',room(lay(1.5,(0,bp(np.sign(cr)*np.abs(cr)**.4,300,2100)*hump(.9,.7)),(.9,knock(120,.4,13)*1.2)),1.1,.3),.5)
# ---- 水 ----
put('surge',lay(3.4,(0,lp(nz(3.4),1500)*np.minimum(1,T(3.4)/.5)*np.exp(-np.maximum(0,T(3.4)-1.4)*1.4)),(.3,bp(nz(2.6),1500,6000)*hump(2.6,1.2)*.45),(.1,sweep(80,46,1.8)*hump(1.8,.8)*.8),*[(1.2+j*.16,bub(280+70*(j%5),.09)*.3) for j in range(11)]),.72)
spl=bp(nz(.9),350,5200)*(ex(.9,7)*.9+np.exp(-((T(.9)-.16)/.07)**2)*.5); put('splash',lay(1.15,(0,spl),(0,sweep(230,80,.2)*ex(.2,16)*.9),(.3,bub(420,.08)*.5),(.42,bub(560,.07)*.4)),.62)
put('drain',lay(3.0,(0,bp(nz(2.9),240,1500)*hump(2.9,.8)*.7*(1+.5*np.sin(2*np.pi*(3+4*T(2.9)/2.9)*T(2.9)))),*[(.2+j*.13,bub(190+40*((j*3)%7)+j*9,.11)*.6) for j in range(18)],(2.3,sweep(300,520,.5)*hump(.5)*.35)),.6)
put('spray_mist',lay(1.4,(0,hp(nz(1.4),4200)*hump(1.4,.4)*.6)),.26); put('spray_rain',lay(1.5,(0,bp(nz(1.4),1100,6200)*hump(1.4,.35)*(.7+.3*np.abs(lp(nz(1.4),30))*3)),*[(.1+j*.06,bub(700+90*(j%6),.04)*.14) for j in range(18)]),.36); put('spray_jet',lay(1.4,(0,bp(nz(1.3),500,4200)*hump(1.3,.3)),(0,lp(nz(1.3),400)*hump(1.3,.3)*.7)),.42)
put('bloom',room(lay(1.3,*[(j*.07,kalimba(m,1.,.9)) for j,m in enumerate((77,81,84,89,93))],(0,rustle(.4,2500,8000)*.12)),1.2,.35),.52)
# ---- 花台、铁管、阀门 ----
put('leaves',lay(.8,(0,rustle(.7,1400,6500,28)),(.1,rustle(.4,800,3000,20)*.6)),.46); put('scrape',room(lay(1.2,(0,bp(nz(.9),700,3600)*np.abs(lp(nz(.9),36))*3*hump(.9,.6)),(.85,modes([410,980,1740,2600],.6,[7,9,13,18],[1,.7,.5,.3])*.8)),.9,.25),.5)
put('metal',lay(.6,(0,modes([880,2210,3480],.5,[13,17,24],[1,.5,.3])),(.11,modes([990,2430,3700],.45,[13,17,24],[.8,.45,.3]))),.46); put('scrub',lay(.5,(0,rustle(.2,900,4200,60)),(.2,rustle(.22,700,3400,60)),(.12,bub(230,.1)*.5)),.5)
put('lever',lay(.7,(0,knock(300,.2,30)),(.16,modes([700,1650],.3,[16,22],[.8,.4])),(.3,bp(np.sign(cr[:int(.3*SR)])*np.abs(cr[:int(.3*SR)])**.4,350,2300)*hump(.3)*.25)),.5)
put('wheel',room(lay(1.6,*[(j*.13,knock(210+16*(j%3),.16,36)*(.9-.05*j)) for j in range(8)],(0,lp(nz(1.3),300)*hump(1.3)*.8),(1.1,modes([523,1187,1741],.4,[8,11,14],[1,.6,.4])*.5)),1.,.25),.6); put('dial',lay(.35,(0,modes([1750,3150],.1,[60,80],[1,.6])),(.05,knock(420,.2,40)*.8)),.44)
# ---- 种子、幼苗 ----
put('touch',lay(.9,(0,sweep(330,350,.7)*hump(.7,1.4)*.6),(0,kalimba(77,.8,.6)),(.2,kalimba(81,.7,.4))),.4); put('alive',lay(1.4,(0,knock(70,.2,18)*.9),(.28,knock(64,.2,18)*.7),(.62,celesta(81,.8,.8)),(.72,celesta(88,.7,.7))),.5)
put('bell',room(lay(2.4,*[(j*.16,modes([1760+j*70,3310+j*90],.5,[9,13],[1,.4])*.5) for j in range(8)],(1.4,glock(89,1.,.8)),(1.5,glock(93,.9,.7))),1.2,.35),.45); put('curtain',lay(1.1,(0,rustle(.8,900,4800,34)),*[(.05+j*.07,modes([2300+j*60],.08,[50],[1])*.4) for j in range(10)]),.46)
put('green',room(lay(2.2,*[(j*.10,celesta(m,1.5,.8)) for j,m in enumerate((65,69,72,77,81,84,89))],(.3,strings(77,1.2,1.4,.4,.7)),(.3,strings(72,1.2,1.4,.4,.7))),1.8,.45),.6)
# ---- 机器人 ----
put('button',room(lay(1.3,(0,modes([392,880,1500],.8,[7,10,14],[1,.6,.4])),(.02,knock(160,.3,18)),(.35,sweep(520,70,.8)*hump(.8,.6)*.35)),1.,.25),.6); put('steam',lay(.9,(0,hp(nz(.8),2400)*ex(.8,5)),(0,bp(nz(.4),700,2400)*ex(.4,9)*.7)),.42); put('stomp',lay(.4,(0,knock(92,.3,16)),(0,modes([310,740],.25,[18,26],[.5,.3]))),.5)
put('pull',room(lay(1.2,(0,modes([330,760,1410],.5,[9,13,18],[1,.6,.4])),(.02,sweep(150,520,.22)*hump(.22)*.8),(.2,hp(nz(.6),2200)*ex(.6,7)*.7)),.9,.25),.62); put('tug',lay(.5,(0,bp(np.sign(cr[:int(.35*SR)])*np.abs(cr[:int(.35*SR)])**.4,300,1900)*hump(.35)),(0,knock(140,.2,24)*.5)),.46); put('crawl',lay(.22,(0,modes([260,610,1180],.18,[24,32,40],[1,.5,.3])),(0,lp(nz(.05),1800)*ex(.05,70)*.4)),.3)
put('hatch',room(lay(1.1,(0,bp(np.sign(cr)*np.abs(cr)**.4,260,1700)*hump(.9,.7)*.5),(.7,modes([240,560,1120],.4,[8,12,18],[1,.6,.4]))),1.,.3),.52); put('off',lay(1.7,(0,sum(np.sin(h*2*np.pi*np.cumsum(180*(1-.8*T(1.5)/1.5))/SR)/h for h in(1,2,3))*np.exp(-T(1.5)*1.2)*.5)),.4)
put('wake',room(lay(3.4,(0,sum(np.sin(h*2*np.pi*np.cumsum(46+110*np.minimum(1,T(1.6)/1.3))/SR)/h for h in(1,2,3))*hump(1.6,.6)*.35),*[(1.2+j*.13,glock(m,1.4,.7)) for j,m in enumerate((77,81,84,89))],(1.3,strings(77,1.2,1.6,.4,.8)),(1.3,strings(69,1.2,1.6,.4,.8))),2.2,.5),.62)
put('badge',room(lay(2.,*[(a,marimba(m,1.2,1.)) for a,m in((0,72),(.15,77),(.30,81),(.45,84))],(.6,glock(101,1.4,.8)),(.6,strings(77,.8,1.6,.2,.6)),(.6,strings(72,.8,1.6,.2,.6))),1.8,.4),.65)
put('fly',lay(1.7,(0,bp(nz(1.5),500,3200)*hump(1.5,.8)*.5),(0,sweep(300,900,.7)*hump(.7)*.22),(.8,sweep(900,380,.8)*hump(.8)*.18)),.36); put('land',lay(.4,(0,sweep(140,60,.2)*ex(.2,16)),(0,rustle(.2,700,3000)*.4)),.5); put('slide',lay(1.5,(0,rustle(1.2,900,5200,50)*.8),(0,sweep(880,300,1.2)*hump(1.2)*.25),(1.15,sweep(150,64,.22)*ex(.22,15)*.8)),.5)
put('finish',room(lay(3.6,*[(a,marimba(m,1.6,1.)) for a,m in((0,72),(.18,77),(.36,81),(.54,84),(.90,82),(1.08,84),(1.26,89))],*[(1.26,strings(m,1.6,1.7,.2,.9)) for m in(65,69,72,77,81)],(1.26,timp(41,2.,.8)),(1.26,glock(101,2.,.6)),*[(1.26,hum(m,1.5,.6,3,m)) for m in(65,69,72)]),2.4,.45),.7)
# ---- 脚步 ----
put('step_g',lay(.2,(0,bp(nz(.13),800,4200)*np.abs(lp(nz(.13),70))*3*ex(.13,18)),(0,sweep(110,70,.06)*ex(.06,40)*.35)),.32); put('step_w',lay(.18,(0,knock(205,.15,38)),(0,lp(nz(.04),2600)*ex(.04,80)*.2)),.38); put('step_s',lay(.13,(0,knock(330,.09,62)*.8),(0,bp(nz(.05),1500,5000)*ex(.05,75)*.35)),.32)
for i in(1,2,3): put(f'step_wet_{i}',lay(.34,(0,bp(nz(.28),500,4200)*hump(.28,.7)*(.5+np.abs(lp(nz(.28),40))*3)),(.05,bub(300+60*i,.07)*.5),(.14,bub(420+50*i,.06)*.35)),.34)
# ---- 哼歌（肚子里：有歌声才能往前爬）、环境声 ----
def loopify(x,d,c=1.2): n=int(d*SR); k=int(c*SR); x=x[:n+k].copy(); w=np.sqrt(np.linspace(0,1,k)); x[:k]=x[:k]*w+x[n:n+k]*w[::-1]; return x[:n]
q=60/80; H=np.zeros(int((32*q+2.4)*SR))
for x,b,d in seq(T1): h=hum(x,d*q*.97,1.,1,3); i=int(b*q*SR); h=h[:len(H)-i]; H[i:i+len(h)]+=h
Hr=room(H,2.4,.45)[:len(H)]; tail=Hr[int(32*q*SR):]; Hr=Hr[:int(32*q*SR)]; Hr[:len(tail)]+=tail; put('hum_loop',Hr,.55)
D=9.; L=D+1.6; slow=lambda f,a=1.: 1+a*np.clip(lp(nz(L),f)*np.sqrt(SR/f)*.7,-.8,1.4)
def birds(n,far=1.):
    y=np.zeros(int(L*SR))
    for _ in range(n):
        f=R.uniform(2300,4600); at=R.uniform(0,L-1.1); k=R.integers(2,6); g=R.uniform(.12,.4)*far; typ=R.integers(3)
        for j in range(k): d=R.uniform(.05,.11); u=sweep(f*(1+.10*(j%2)),f*[1.35,.78,1.08][typ],d)*hump(d,1.2)*g; i=int((at+j*R.uniform(.10,.16))*SR); u=u[:max(0,len(y)-i)]; y[i:i+len(u)]+=u
    return room(y,1.6,.5)[:len(y)]
put('amb_yard',loopify(birds(26)+bp(nz(L),900,3800)*slow(.4,.7)*.030+lp(nz(L),500)*slow(.3,.6)*.06,D),.30)
dr=np.zeros(int(L*SR)); at=.1
while at<L-.4: g=bub(R.uniform(700,1700),R.uniform(.03,.06))*R.uniform(.1,.5); i=int(at*SR); dr[i:i+len(g)]+=g; at+=R.uniform(.18,.75)
put('amb_house',loopify(lp(birds(11,.7),2600)+room(dr,2.2,.8)[:len(dr)]*.55+bp(nz(L),700,2600)*slow(.35,.8)*.022+lp(nz(L),300)*.05,D),.30)
lap=np.zeros(int(L*SR)); at=.1
while at<L-1.6: g=bp(nz(1.3),260,1900)*hump(1.3,2.2)*R.uniform(.5,1); i=int(at*SR); lap[i:i+len(g)]+=g; at+=R.uniform(.6,1.2)
for _ in range(26): g=bub(R.uniform(320,900),R.uniform(.05,.1))*R.uniform(.08,.35); i=int(R.uniform(0,L-.3)*SR); lap[i:i+len(g)]+=g
put('amb_water',loopify(lap+lp(nz(L),420)*slow(.5,.4)*.4,D),.40)
put('amb_spray',loopify(bp(nz(L),700,5600)*slow(1.4,.5)+lp(nz(L),380)*slow(1.,.4)*.8+birds(0),D),.40)
be=lp(nz(L),170)*1.0+bp(nz(L),240,420)*slow(.3,.8)*.12
for k in range(int(L*2)):
    g=lay(.4,(0,knock(74,.3,15)),(0,modes([210,470],.2,[20,30],[.4,.2])))*.42; i=int(k*.5*SR); g=g[:max(0,len(be)-i)]; be[i:i+len(g)]+=g
    if k%4==3: g=hp(nz(.3),2600)*ex(.3,9)*.05; i=int((k*.5+.2)*SR); g=g[:max(0,len(be)-i)]; be[i:i+len(g)]+=g
put('amb_belly',loopify(room(be,1.8,.35)[:len(be)],D,1.0),.38)
if __name__=='__main__':
    O=sys.argv[1]; os.makedirs(O,exist_ok=True); tot=0
    for k,x in S.items():
        y=resample_poly(x,80,147)
        if not k.startswith('amb_') and k!='hum_loop': e=np.abs(y)>.0022; n=len(y)-int(np.argmax(e[::-1])) if e.any() else len(y); y=fade(y[:n],.0002,.03) if n>800 else y
        tot+=len(y); sf.write(f'{O}/{k}.wav',np.clip(y,-.99,.99),OUT,subtype='PCM_16')
    print(len(S),'个',round(tot/OUT,1),'秒',round(tot*2/1e6,2),'MB')
