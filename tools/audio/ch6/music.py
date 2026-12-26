"""第六章的曲子（Claude 作曲，2026-12-26）。主题「水的歌」：北欧民歌常用的多利亚调式（D），冻住的时候是小调色彩，水流回来以后同一段旋律变成大调。
全部用算式合成：哈当厄尔提琴（带共鸣弦的民间小提琴）、坎特勒琴、柳笛、框鼓、口弦、雪橇铃、哼唱。没有采样，没有用现成的歌。
石巨人那首不放任何低低的「咚」，云桥那首不放风声：那两个声音是玩法里的线索。
用法：python3 music.py 输出目录 [只做哪几首]。乐器底子用 ../ch3/synth.py。"""
import sys, json, os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../ch3'))
from synth import *
import soundfile as sf
N={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def nt(s): return N[s[:-1]]+12*(int(s[-1])+1)
def seq(txt):
    t=0;o=[]
    for w in txt.split():
        if w=='|': continue
        a,b=w.split(':'); b=float(b)
        if a!='r': o.append((nt(a),t,b))
        t+=b
    return o,t
# ---------- 乐器 ----------
def fiddle(m,d,v=1.,orn=0,at=.055,dr=.22,bright=1.):
    """哈当厄尔提琴：弓弦的锯齿波过一遍琴身的共鸣，音头带一点沙沙声；orn=1 前面加一个小装饰音；底下的共鸣弦（D、A）一直轻轻响"""
    f=hz(m); L=d+.16; t=T(L); e=np.minimum(1,t/at)**.8*np.where(t>d-.03,np.exp(-(t-d+.03)*13),1)*(.86+.14*np.exp(-t*3)); vb=np.clip((t-.28)/.4,0,1)*.0052*np.sin(2*np.pi*5.4*t+R.uniform(0,6)); pit=f*(1+vb-.010*np.exp(-t*34))
    if orn: k=t<.065; pit=np.where(k,pit*2**(orn*2/12 if orn>0 else orn*2/12),pit)
    ph=2*np.pi*np.cumsum(pit)/SR; H=int(min(26,11000/f)); x=sum(np.sin(h*ph+h*.7)/h**.95 for h in range(1,H+1)); y=.30*x
    for c,w,g in((290,90,.9),(470,120,.8),(980,260,.55),(1700,500,.35),(2900,900,.40*bright)): y+=g*bp(x,max(60,c-w),c+w,1)
    y+=bp(R.normal(size=len(t)),1800,7000)*(.05+.45*np.exp(-t*28)); y=lp(y,7200)*e*v*.066
    if dr: y+=dr*v*.030*sum(np.sin(2*np.pi*hz(q)*t+R.uniform(0,6))*(1+.4*np.sin(2*np.pi*.7*t+q)) for q in(62,69,74))*np.minimum(1,t/.12)*np.where(t>d,np.exp(-(t-d)*9),1)
    return fade(y,.004,.05)
def kan(m,d=3.4,v=1.,bright=.52):
    """坎特勒琴：细钢弦，清亮，余音很长"""
    x=pluck(m,d,1.,bright,.9988 if m<70 else .9982); t=T(d)[:len(x)]; f=hz(m); return fade((x*np.exp(-t*.55)+.05*np.sin(2*np.pi*f*2.003*t)*np.exp(-t*2.6))*v*.92,.0008,.12)
def willow(m,d,v=1.,scoop=.5):
    """柳笛：没有指孔的木哨，气声多，音头从下面滑上来"""
    f=hz(m); t=T(d+.14); e=np.minimum(1,t/.06)*np.where(t>d-.04,np.exp(-(t-d+.04)*15),1); vb=np.clip((t-.35)/.5,0,1)*.0060*np.sin(2*np.pi*5.0*t+R.uniform(0,6)); ph=2*np.pi*np.cumsum(f*(1+vb-.022*scoop*np.exp(-t*24)))/SR
    x=np.sin(ph)+.16*np.sin(2*ph+.4)+.13*np.sin(3*ph)+.03*np.sin(5*ph); n=R.normal(size=len(t)); br=bp(n,f*.95,min(12000,f*2.2))*.10+bp(n,3000,10000)*.035+bp(n,f*1.4,min(14000,f*5))*np.exp(-t*32)*.22; return fade((x*.19+br*.55)*e*v,.008,.05)
def frame(v=1.,f=92,d=.62): t=T(d); return fade((np.sin(2*np.pi*(f*t+f*.55*(1-np.exp(-t*30))/30))*np.exp(-t*8.5)*.60+np.sin(2*np.pi*f*1.62*t)*np.exp(-t*15)*.16+bp(R.normal(size=len(t)),300,2400)*np.exp(-t*60)*.42)*v,.0012,.06)
def slap(v=1.): t=T(.14); return fade((bp(R.normal(size=len(t)),700,4200)*np.exp(-t*70)*.8+np.sin(2*np.pi*330*t)*np.exp(-t*50)*.3)*v*.30,.0008,.03)
def sleigh(v=1.,d=.20):
    t=T(d); x=sum(np.sin(2*np.pi*f*t+R.uniform(0,6))*np.exp(-t*R.uniform(16,30)) for f in(3520,4310,5180,5870,6640,7480,8630)); return fade((x*.10+hp(R.normal(size=len(t)),6500)*np.exp(-t*34)*.20)*v*.24,.0012,.03)
def jaw(d,v=1.,vow=0.):
    """口弦「嘚儿——」：D2 的低音，嘴形一动，音色就跟着变"""
    t=T(d); ph=2*np.pi*hz(38)*t; x=sum(np.sin(h*ph)/h**.35 for h in range(1,34)); c=np.linspace(650+900*vow,1500-700*vow,6); n=len(t)//6+1; y=np.zeros(len(t)); w=np.interp(np.arange(len(t)),np.arange(6)*n+n/2,np.arange(6))
    for i,q in enumerate(c): y+=bp(x,q*.86,q*1.16,1)*np.clip(1-np.abs(w-i),0,1)
    return fade((y+.18*lp(x,300))*np.exp(-t*4.2)*v*.10,.001,.03)
def hum(m,d,v=1.,n=4,at=.5,rl=.9,cut=1500):
    """闭着嘴哼：几个人各差一点点"""
    f=hz(m); t=T(d+rl); e=np.minimum(1,t/at)**1.2*np.where(t>d,np.clip(1-(t-d)/rl,0,1)**1.5,1); y=np.zeros(len(t))
    for k in range(n): vb=.0040*np.clip((t-.4)/.6,0,1)*np.sin(2*np.pi*(4.7+R.uniform(0,.9))*t+R.uniform(0,6)); p=2*np.pi*np.cumsum(f*2**(R.normal(0,7)/1200)*(1+vb))/SR+R.uniform(0,6); y+=np.sin(p)+.45*np.sin(2*p+.3)+.16*np.sin(3*p)+.07*np.sin(4*p)
    return fade((lp(y/n,cut)*.24+bp(R.normal(size=len(t)),500,1800)*.006)*e*v,.02,.08)
def horn(m,d,v=1.):
    """山羊角号：很远、很圆的低音"""
    f=hz(m); t=T(d+.5); e=np.minimum(1,t/.38)**1.4*np.where(t>d,np.exp(-(t-d)*6),1); ph=2*np.pi*np.cumsum(f*(1+.0025*np.sin(2*np.pi*4.2*t)-.012*np.exp(-t*7)))/SR; b=e**1.6; x=np.sin(ph)+b*(.55*np.sin(2*ph)+.32*np.sin(3*ph)+.16*np.sin(4*ph)+.08*np.sin(5*ph)); return fade(lp(x,1300)*e*v*.17,.02,.1)
def glass(m,d=3.2,v=1.): f=hz(m); t=T(d); e=np.minimum(1,t/.018); return fade((np.sin(2*np.pi*f*t)+.18*np.sin(2*np.pi*f*2.32*t)*np.exp(-t*4)+.08*np.sin(2*np.pi*f*4.25*t)*np.exp(-t*9)+.35*np.sin(2*np.pi*f*1.0025*t))*np.exp(-t*1.55)*e*v*.17,.003,.15)
# ---------- 和弦、主题 ----------
CH={'Dm':'D3 A3 D4 F4','Dm9':'D3 A3 E4 F4','Am':'A2 E3 A3 C4','Am7':'A2 E3 G3 C4','F':'F2 C3 A3 F4','Fadd':'F2 C3 G3 A3','C':'C3 G3 C4 E4','G':'G2 D3 B3 D4','G/B':'B2 G3 D4 G4','Bb':'A#2 F3 A#3 D4','Gm':'G2 D3 A#3 D4','D5':'D3 A3 D4 A4','Dsus':'D3 A3 D4 G4','A':'A2 E3 A3 C#4','A7':'A2 E3 G3 C#4','Asus':'A2 E3 A3 D4','D':'D3 A3 D4 F#4','D/F#':'F#2 D3 A3 D4','Bm':'B2 F#3 B3 D4','Bm7':'B2 F#3 A3 D4','Em':'E3 B3 E4 G4','Em7':'E2 B2 G3 D4','Gadd':'G2 D3 A3 B3','Dadd':'D3 A3 E4 F#4','Gmaj':'G2 D3 F#3 B3','F#m':'F#2 C#3 A3 C#4','E':'E2 B2 G#3 D4'}
ch=lambda n:[nt(x) for x in CH[n].split()]; Pn=lambda i,a=.5:a*np.sin(i*2.39); J=lambda s=.006:R.normal(0,s)
TA='D5:1 A5:1.5 G5:.5 F5:1 | E5:1 F5:.5 E5:.5 C5:2 | C5:1 D5:1 F5:1.5 G5:.5 | A5:4 | B5:1 A5:1 G5:1.5 A5:.5 | F5:1 E5:.5 D5:.5 C5:2 | D5:1 E5:1 G5:1 E5:1 | D5:4'
TB='F5:1.5 G5:.5 A5:1 C6:1 | B5:1.5 A5:.5 G5:2 | A5:1 G5:1 E5:1 F5:1 | G5:1 E5:1 D5:2 | F5:1.5 G5:.5 A5:1 D6:1 | C6:1 B5:.5 A5:.5 G5:2 | F5:1 E5:1 C5:1 E5:1 | D5:4'
HA='Dm Am F Dm G F C Dm'.split(); HB='F G Am G Dm C Am Dm'.split()
MAJ=lambda s:s.replace('F5','F#5').replace('F4','F#4').replace('C5','C#5').replace('C6','C#6')
TAm,TBm=MAJ(TA),MAJ(TB); HAm='D A Bm A G A Em7 D'.split(); HBm='D/F# G Bm7 G D A F#m D'.split()
def mel(m,txt,b0,q,f,beats=4):
    for x,b,d in seq(txt)[0]: f(x,(b0*beats+b)*q,d*q)
def mk(n,q,beats=4,wet=.34,room=2.8): m=Mix(n*beats*q,wet,room); m.len=n*beats*q; return m
def pad(m,n,t,d,v=.45,cut=1500,at=1.,up=12): [m.add(strings(x+up,d,v,at,1.2,cut),t,Pn(x),1.2) for x in n[1:]]
# ---------- 曲子 ----------
def camp():
    """雪山上的红房子：安静，天很高。坎特勒琴先一个人弹，柳笛进来，再是提琴"""
    q=60/74; bars=HA+HA+HB+HA; m=mk(len(bars),q,wet=.42,room=3.4)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); L=i//8; m.add(bass(n[0],3.2*q,.34),t); pad(m,n,t,4*q,(.30,.42,.50,.40)[L],1400,1.2)
        for k,p in enumerate((0,2,1,3,2,1) if L else (0,1,2)): m.add(kan(n[p]+12*(p>0),3.2,.30 if L else .34),t+(k*.5+(.5 if L else 1))*q+J(),-.35+.12*k,1.3)
        if L>=1 and i%4==3: m.add(glass(n[2]+24,3.4,.34),t+2*q,.5,1.7); m.add(glass(n[3]+24,3.4,.26),t+3*q,.6,1.7)
    mel(m,TA,0,q,lambda x,t,d:m.add(kan(x,3.4,.78),t,.08,1.2)); mel(m,TA,8,q,lambda x,t,d:m.add(willow(x,d*.94,.62),t,-.12,1.4))
    mel(m,TB,16,q,lambda x,t,d:(m.add(fiddle(x-12,d*.98,.62,at=.10),t,.18,1.3),m.add(kan(x,2.6,.26),t+.01,-.3,1.3))); mel(m,TA,24,q,lambda x,t,d:(m.add(willow(x,d*.94,.54),t,-.12,1.5),m.add(hum(x-12,d*.96,.42,3,.18,.4),t,.25,1.3)))
    return m
def think():
    """动脑筋：汤团蹲下来想。拨奏迈着小步，单簧管问一句，坎特勒琴答一句"""
    q=60/98; bars='Dm Dm G Dm F C Am Am Dm Dm G Dm F Am G Dm  F F C G Dm Am G A7'.split(); m=mk(len(bars),q,wet=.26,room=2.2)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c)
        for k,(p,v) in enumerate(((0,.84),(2,.40),(1,.60),(2,.40))): m.add(pizz(n[p]+(12 if p>1 else 0),.5,v),t+k*q+J(.004),-.22+.1*k)
        if i%2: m.add(pizz(n[1]+12,.35,.34),t+3.5*q,.2)
        m.add(block(.22,740),t+1.5*q,-.5,.8); m.add(block(.15,980),t+3*q,.5,.8)
        for x in n[1:]: m.add(strings(x+12,4*q,.24 if i<16 else .34,1.1,1.1,1200),t,Pn(x),1.1)
    K='D4:.5 F4:.5 A4:1 r:.5 G4:.5 F4:1 | E4:1 D4:2 r:1 | r:4 | r:4 | A4:.5 C5:.5 A4:1 r:.5 G4:.5 F4:1 | G4:1 E4:2 r:1 | r:4 | r:4 | D4:.5 F4:.5 A4:1 r:.5 B4:.5 A4:1 | G4:1 F4:1 D4:1 r:1 | r:4 | r:4 | F4:.5 G4:.5 A4:1 C5:1 A4:1 | G4:1 E4:1 C4:1 r:1 | r:4 | r:4'
    A='r:4 | r:4 | B4:.5 A4:.5 G4:.5 A4:.5 B4:1 D5:1 | A4:3 r:1 | r:4 | r:4 | E5:.5 D5:.5 C5:.5 B4:.5 C5:1 A4:1 | E4:3 r:1 | r:4 | r:4 | B4:.5 D5:.5 G5:1 F5:.5 E5:.5 D5:1 | A4:3 r:1 | r:4 | r:4 | B4:.5 A4:.5 G4:.5 B4:.5 D5:1 E5:1 | D5:3 r:1'
    mel(m,K,0,q,lambda x,t,d:m.add(clar(x,d*.88,.72),t,.08,1.1)); mel(m,A,0,q,lambda x,t,d:m.add(kan(x,2.2,.66),t,-.18,1.2))
    mel(m,TB.split('| G5:1 E5:1 D5:2')[0]+'| G5:1 E5:1 D5:2',16,q,lambda x,t,d:(m.add(clar(x-12,d*.92,.58),t,.08,1.1),m.add(kan(x,1.8,.30),t,-.3,1.2))); mel(m,'A4:1 F4:1 D4:2 | C5:1 A4:1 E4:2 | B4:1 A4:.5 G4:.5 D5:2 | C#5:2 E5:1 r:1',20,q,lambda x,t,d:m.add(clar(x,d*.9,.62),t,.08,1.1))
    return m
def ice():
    """冰窗：玻璃一样亮的琶音，慢慢转，像一根水管在脑子里转来转去。没有拍子催人"""
    q=60/60; bars='Dm9 Fadd C G Dm9 Bb Gm Asus Dm9 Fadd Am7 G Bb C Dm9 Dsus'.split(); m=mk(len(bars),q,wet=.52,room=4.2)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); m.add(bass(n[0],3.6*q,.24),t); [m.add(strings(x+12,4*q,.34,1.8,2.2,1300),t,Pn(x,.6),1.5) for x in n[1:]]
        for k,p in enumerate((1,3,2,3,1,2) if i%2==0 else (3,2,1,2,3,1)): m.add(celesta(n[p]+24,2.6,.30 if k%3==0 else .20),t+k*.6667*q+J(.01),-.5+.2*k,1.6)
        if i%4==2: m.add(glass(n[3]+24,4.,.30),t+1.5*q,.6,1.8)
        if i%4==0: m.add(kan(n[0]+12,4.,.32),t,-.3,1.5); m.add(kan(n[2]+12,4.,.26),t+1.0*q,.2,1.5)
    for x,b,d in seq('r:4 | r:2 A4:1 C5:1 | E5:3 D5:1 | B4:4 | r:4 | r:2 D5:1 F5:1 | D5:2 A#4:2 | A4:4 | r:4 | r:2 C5:1 A4:1 | E5:3 G5:1 | D5:4 | F5:2 D5:2 | E5:1 C5:1 G4:2 | A4:4 | r:4')[0]: m.add(willow(x,d*q*.95,.30,.8),b*q,.22,2.)
    return m
def wind():
    """风口广场：一步一步试着走，拨奏的小碎步加框鼓，走两步停一停"""
    q=60/112; A='Dm Dm Bb C Dm Dm Gm A7'.split(); B='F C Dm Am Bb C Dm A7'.split(); bars=A+A+B+A; m=mk(len(bars),q,wet=.22,room=1.9)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); L=i//8
        for k,(p,v) in enumerate(((0,.9),(0,.4),(2,.55),(1,.45),(0,.75),(3,.4),(2,.5),(1,.4))): m.add(pizz(n[p]+(12 if p>1 else 0),.34,v*.82),t+k*.5*q+J(.003),-.25+.07*k,.9)
        m.add(frame(.42),t,0,.8); m.add(frame(.24,118),t+1.5*q,.1,.8); m.add(frame(.30,104),t+2.5*q,.05,.8); m.add(slap(.42),t+3*q,.3,.8)
        if L>0: [m.add(shaker(.42 if k%2 else .18,.06),t+k*.5*q,.5,.4) for k in range(8)]
        if L in(1,2,3): pad(m,n,t,4*q,.30,1100,.7)
    K='D5:.5 r:.5 F5:.5 r:.5 E5:.5 D5:.5 A4:1 | r:4 | D5:.5 r:.5 F5:.5 r:.5 A#5:.5 A5:.5 F5:1 | E5:1 G5:1 E5:1 r:1 | D5:.5 r:.5 A5:.5 r:.5 G5:.5 F5:.5 E5:1 | D5:1 F5:1 r:2 | G5:.5 F5:.5 D5:.5 A#4:.5 D5:1 G4:1 | A4:1 C#5:1 E5:1 r:1'
    K2='A4:.5 C5:.5 F5:1 A5:1 F5:1 | G5:1.5 E5:.5 C5:1 r:1 | F5:.5 E5:.5 D5:1 A5:1 D5:1 | E5:1.5 C5:.5 A4:1 r:1 | D5:.5 F5:.5 A#5:1 A5:1 F5:1 | G5:1 E5:1 C5:1 E5:1 | F5:1 E5:1 D5:1 A4:1 | C#5:1 E5:1 A4:1 r:1'
    mel(m,K,0,q,lambda x,t,d:m.add(kan(x,1.2,.60),t,.12,1.)); mel(m,K,8,q,lambda x,t,d:(m.add(clar(x-12,d*.8,.64),t,-.1,1.),m.add(kan(x,1.,.30),t,.3,1.))); mel(m,K2,16,q,lambda x,t,d:m.add(fiddle(x-12,d*.9,.60,at=.03),t,.12,1.)); mel(m,K,24,q,lambda x,t,d:(m.add(kan(x,1.2,.52),t,.2,1.),m.add(clar(x-12,d*.8,.50),t,-.15,1.)))
    return m
def towers():
    """三座塔：三拍子的山里舞曲，一座塔接一座塔地转起来"""
    q=60/138; H1='D G G D D G A A'.split(); H2='D G Em A G D A7 D'.split(); bars=H1+H2+H1+H2+'Bm G D A Bm G Em A'.split()+H2; m=mk(len(bars),q,3,wet=.28,room=2.2)
    for i,c in enumerate(bars):
        t=i*3*q; n=ch(c); L=i//8; m.add(pizz(n[0],.6,.95),t,-.15); m.add(pizz(n[2]+12,.35,.46),t+q,.2); m.add(pizz(n[3]+12,.35,.40),t+2*q,.28); m.add(frame(.42),t,0,.8); m.add(slap(.30),t+2*q+J(.004),.3,.8)
        if L>=2: m.add(frame(.22,120),t+1.5*q,.1,.8); m.add(sleigh(.30),t+q,.5,.8); m.add(sleigh(.22),t+2*q,.5,.8)
        if L>=1: pad(m,n,t,3*q,.34 if L!=4 else .5,1500,.6)
        if L==4: [m.add(kan(n[p]+12,2.2,.30),t+k*.5*q,-.3+.12*k,1.2) for k,p in enumerate((0,1,2,3,2,1))]
    A='D5:1 F#5:1 A5:1 | B5:1.5 A5:.5 F#5:1 | G5:1 B5:1 A5:1 | F#5:2 E5:1 | D5:1 F#5:1 A5:1 | B5:1.5 C#6:.5 D6:1 | C#6:1 A5:1 B5:1 | A5:3'
    B='D6:1 C#6:.5 B5:.5 A5:1 | B5:1 A5:.5 G5:.5 F#5:1 | G5:1 F#5:.5 E5:.5 D5:1 | E5:2 F#5:1 | G5:1 B5:1 D6:1 | C#6:1 A5:1 F#5:1 | E5:1 G5:.5 F#5:.5 E5:1 | D5:3'; C='D5:1.5 E5:.5 F#5:1 | G5:2 D5:1 | F#5:1.5 G5:.5 A5:1 | E5:3 | D5:1.5 E5:.5 F#5:1 | B5:2 A5:1 | G5:1 F#5:1 E5:1 | C#5:2 E5:1'
    fd=lambda v,o=0,pn=.1:lambda x,t,d:m.add(fiddle(x-o,d*.93,v,orn=(1 if d>=1.4*q else 0),at=.035),t,pn,1.)
    mel(m,A,0,q,fd(.62,12),3); mel(m,B,8,q,fd(.62,12),3); mel(m,A,16,q,fd(.60),3); mel(m,B,24,q,fd(.60),3); mel(m,A,16,q,lambda x,t,d:m.add(fiddle(x-12,d*.93,.26,at=.04,dr=0),t,-.3,1.),3)
    mel(m,C,32,q,lambda x,t,d:m.add(willow(x+12 if x<76 else x,d*.94,.46),t,-.12,1.3),3); mel(m,B,40,q,lambda x,t,d:(m.add(fiddle(x,d*.93,.56,at=.035),t,.1,1.),m.add(willow(x,d*.9,.28),t,-.3,1.2)),3)
    return m
def storm():
    """风暴云桥：鼓点赶着人跑，低音弦乐一阵一阵，躲好的时候也还在催"""
    q=60/140; A='Dm Dm Bb C Dm Dm Gm A'.split(); B='F C Gm Dm Bb F Gm A'.split(); bars=A+A+B+A; m=mk(len(bars),q,wet=.26,room=2.2)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); L=i//8
        for k in range(8): m.add(strings(n[0] if k%4 else n[0],.42*q,1.5 if k%4==0 else 1.,.025,.10,1500),t+k*.5*q,-.2,.7); m.add(strings(n[1]+(0 if k%2 else 12),.42*q,.62,.025,.10,1700),t+k*.5*q,.25,.7)
        for k,v,f in((0,.85,70),(1.5,.45,92),(2,.35,92),(3,.62,78),(3.5,.34,100)): m.add(frame(v,f,.8),t+k*q,0,.9)
        for k in range(8): m.add(slap(.20 if k%2 else .10),t+k*.5*q,.35,.7)
        if L>0: pad(m,n,t,4*q,.62,1900,.35)
        if i%8==7: [m.add(frame(.35+.08*k,84+6*k,.5),t+(2+k*.25)*q,.1,.9) for k in range(8)]
    K='D5:.5 D5:.5 A5:1 G5:.5 F5:.5 E5:1 | F5:.5 E5:.5 D5:2 r:1 | D5:.5 F5:.5 A#5:1 A5:.5 G5:.5 F5:1 | E5:.5 F5:.5 G5:2 r:1 | D5:.5 D5:.5 A5:1 G5:.5 F5:.5 E5:1 | F5:.5 G5:.5 A5:2 r:1 | A#5:1 A5:.5 G5:.5 D5:2 | C#5:1 E5:1 A5:2'
    K2='C6:1.5 A5:.5 F5:2 | G5:1.5 E5:.5 C5:2 | A#5:1.5 G5:.5 D5:2 | F5:1 E5:1 D5:2 | D6:1.5 A#5:.5 F5:2 | C6:1 A5:1 F5:2 | A#5:1 A5:1 G5:1 F5:1 | E5:2 C#5:2'
    fd=lambda v,o,pn:lambda x,t,d:m.add(fiddle(x-o,d*.92,v,at=.025),t,pn,1.)
    mel(m,K,0,q,fd(.66,12,.1)); mel(m,K,8,q,fd(.62,0,.12)); mel(m,K,8,q,fd(.36,12,-.25)); mel(m,K2,16,q,lambda x,t,d:(m.add(horn(x-24,d*.95,.95),t,-.2,1.2),m.add(strings(x,d*.98,1.3,.12,.4,3000),t,.2,1.))); mel(m,K,24,q,fd(.62,0,.12)); mel(m,K,24,q,lambda x,t,d:m.add(horn(x-24,d*.9,.6),t,-.25,1.1))
    return m
def sled():
    """佑佑驾雪橇：雪橇铃、口弦、提琴，一路往下冲的跳舞曲"""
    q=60/148; H1='D G A A D G A D'.split(); H2='D D A A D D A D'.split(); H3='Bm G D A Bm G A A7'.split(); bars=H1+H2+H1+H3+H2; m=mk(len(bars),q,wet=.22,room=1.8)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); L=i//8
        for k in range(4): m.add(pizz(n[0] if k%2==0 else n[1],.4,.86),t+k*q,-.2); m.add(pizz(n[2+(k%2)]+12,.28,.42),t+(k+.5)*q,.25)
        for k in range(8): m.add(sleigh(.62 if k%2==0 else .34),t+k*.5*q+J(.003),.45,.7)
        for k,v,f in((0,.56,88),(1,.20,120),(1.5,.30,108),(2,.44,92),(3,.24,120),(3.5,.30,108)): m.add(frame(v,f),t+k*q,.05,.7)
        if L in(0,2,4): [m.add(jaw(.36,.85 if k%2==0 else .5,(i+k)%2*.9),t+k*q,-.4,.6) for k in range(4)]
        if L==3: pad(m,n,t,4*q,.62,1900,.4)
    S1='D5:.5 F#5:.5 A5:.5 F#5:.5 B5:.5 A5:.5 F#5:1 | G5:.5 A5:.5 B5:.5 G5:.5 A5:.5 F#5:.5 D5:1 | E5:.5 F#5:.5 G5:.5 E5:.5 A5:.5 G5:.5 F#5:.5 E5:.5 | C#5:.5 E5:.5 A5:.5 G5:.5 E5:2 | D5:.5 F#5:.5 A5:.5 F#5:.5 B5:.5 A5:.5 F#5:1 | G5:.5 A5:.5 B5:.5 D6:.5 B5:.5 A5:.5 G5:1 | E5:.5 G5:.5 F#5:.5 E5:.5 C#5:.5 E5:.5 A4:1 | D5:1 F#5:.5 E5:.5 D5:2'
    S2='A5:.5 D6:.5 C#6:.5 D6:.5 B5:.5 D6:.5 A5:1 | F#5:.5 A5:.5 G5:.5 F#5:.5 E5:.5 F#5:.5 D5:1 | E5:.5 F#5:.5 G5:.5 A5:.5 B5:.5 C#6:.5 D6:1 | C#6:.5 B5:.5 A5:.5 G5:.5 F#5:.5 G5:.5 E5:1 | A5:.5 D6:.5 C#6:.5 D6:.5 B5:.5 D6:.5 A5:1 | F#5:.5 A5:.5 D6:.5 A5:.5 F#5:.5 E5:.5 D5:1 | E5:.5 F#5:.5 G5:.5 E5:.5 C#5:.5 E5:.5 A5:.5 G5:.5 | F#5:.5 E5:.5 D5:1 D5:2'
    fd=lambda v,o=0,pn=.12:lambda x,t,d:m.add(fiddle(x-o,d*.86,v,orn=(1 if d>=.9*q and R.random()<.5 else 0),at=.02),t,pn,.9)
    mel(m,S1,0,q,fd(.58)); mel(m,S2,8,q,fd(.56)); mel(m,S1,16,q,fd(.56)); mel(m,S1,16,q,lambda x,t,d:m.add(willow(x+12 if x<81 else x,d*.8,.26,.2),t,-.3,1.)); mel(m,TAm,24,q,lambda x,t,d:(m.add(fiddle(x,d*.96,.62,at=.05),t,.12,1.1),m.add(horn(x-24,d*.9,.5),t,-.25,1.1))); mel(m,S2,32,q,fd(.56)); mel(m,S2,32,q,lambda x,t,d:m.add(fiddle(x-12,d*.86,.26,at=.02,dr=0),t,-.3,.9))
    return m
def giant():
    """石巨人：很慢，很大，很孤单。远远的号角、哼唱；后半段慢慢暖起来。不放低低的「咚」，那是门后面的线索"""
    q=60/56; bars='Dm Dm Bb F Gm Dm Bb Am  F C Dm Bb F C Gm Dsus D'.split()[:16]; m=mk(len(bars),q,wet=.55,room=4.4)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); L=i//8
        for x in n: m.add(hum(x,4*q,.40+.12*L,4,1.1,1.6,1200),t,Pn(x,.6),1.4)
        m.add(strings(n[0],4*q,1.0,1.5,1.8,700),t,-.1,1.2); [m.add(strings(x+12,4*q,.30+.16*L,1.6,1.8,1300),t,Pn(x,.6),1.4) for x in n[2:]]
        if L: [m.add(kan(n[p]+12,3.8,.26),t+(k+.5)*q+J(.012),-.35+.25*k,1.5) for k,p in enumerate((1,2,3))]
        elif i%2: m.add(kan(n[2]+12,4.,.22),t+2*q,.4,1.7)
    for x,b,d in seq('D3:3 A3:1 | G3:1 F3:3 | D3:2 F3:2 | C3:4 | A#3:3 A3:1 | F3:1 D3:3 | D3:2 F3:1 E3:1 | E3:4')[0]: m.add(horn(x,d*q*.96,.74),b*q,-.1,1.7)
    mel(m,'A4:1.5 C5:.5 F5:2 | E5:1 D5:1 C5:2 | D5:1.5 E5:.5 F5:1 A5:1 | F5:1 D5:1 A#4:2 | A4:1 C5:1 F5:1.5 G5:.5 | E5:2 C5:2 | D5:1 A#4:1 G4:2 | A4:4',8,q,lambda x,t,d:(m.add(fiddle(x,d*.97,.42,at=.16,dr=.1),t,.15,1.6),m.add(hum(x-12,d*.95,.40,3,.25,.6),t,-.2,1.4)))
    return m
def finale():
    """水流回来了：同一段旋律，小调变成大调。竖琴像水一样淌，提琴、柳笛、大家的哼唱一层一层加进来"""
    q=60/78; bars=HAm+HAm+HBm+HAm+['Gadd','D']; m=mk(len(bars),q,wet=.42,room=3.4)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); L=min(3,i//8); end=i>=32; m.add(bass(n[0],3.4*q,.46),t); pad(m,n,t,(7 if end else 4)*q,(.40,.56,.74,.56)[L]*(.7 if end else 1),1600+380*min(L,2),.8)
        A=n[1:]+[x+12 for x in n[1:]]+[n[1]+24]; w=(0,1,2,3,4,5,6,5,4,3,2,1,2,3,4,3)
        if not end: [m.add(harp(A[k_]+(12 if L>=2 and k%4==0 else 0),2.2,(.24 if k%4==0 else .15)*(1+.15*L)),t+k*.25*q+J(.005),-.5+.065*k,1.2) for k,k_ in enumerate(w)]
        if L in(1,2) and not end: m.add(frame(.46,80,.9),t,0,1.); m.add(frame(.26,100),t+2*q,.1,1.); m.add(frame(.30,92),t+3*q,.1,1.); [m.add(sleigh(.20 if k%2 else .10),t+k*.5*q,.5,.8) for k in range(8)]
        if L>=2: [m.add(hum(x+12,4*q,.34,4,.6,.9,1700),t,Pn(x,.6),1.3) for x in n[1:]]
        if i in(7,15,23): m.add(swell(3*q,.9),t+q,0,.9)
        if i%2==1 and L: m.add(glock(n[3]+24,2.8,.16),t+2*q,.6,1.8)
    mel(m,TAm,0,q,lambda x,t,d:(m.add(kan(x,3.,.80),t,.1,1.2),m.add(willow(x,d*.94,.34),t,-.2,1.4))); mel(m,TAm,8,q,lambda x,t,d:(m.add(fiddle(x,d*.97,.60,at=.06),t,.14,1.2),m.add(strings(x-12,d*.98,1.0,.22,.7,2600),t,-.25,1.1)))
    mel(m,TBm,16,q,lambda x,t,d:(m.add(fiddle(x,d*.97,.62,at=.06),t,.14,1.2),m.add(strings(x,d*.98,1.3,.2,.8,3200),t,-.2,1.1),m.add(willow(x+12 if x<79 else x,d*.94,.26),t,-.35,1.4),m.add(hum(x-12,d*.95,.5,4,.15,.4,1800),t,.2,1.2)))
    mel(m,TAm,24,q,lambda x,t,d:(m.add(willow(x,d*.94,.56),t,-.1,1.4),m.add(kan(x+12 if x<76 else x,2.8,.40),t,.25,1.3),m.add(hum(x-12,d*.96,.44,3,.18,.4),t,.2,1.3)))
    n=ch('Dadd'); t=33*4*q; [m.add(kan(x,4.,.50-.04*k),t+k*.17,-.4+.15*k,1.5) for k,x in enumerate((n[0],n[1],n[2]+12,n[3]+12,n[1]+24,n[3]+24))]
    return m
ALL=dict(camp=(camp,-24.5),think=(think,-25),ice=(ice,-27),wind=(wind,-24.5),towers=(towers,-23.5),storm=(storm,-22),sled=(sled,-22.5),giant=(giant,-25.5),finale=(finale,-21.5))
if __name__=='__main__':
    O=sys.argv[1]; os.makedirs(O,exist_ok=True); only=sys.argv[2].split(',') if len(sys.argv)>2 else ALL; J_=json.load(open(O+'/music_len.json')) if os.path.exists(O+'/music_len.json') else {}
    for k in only:
        f,r=ALL[k]; m=f(); y=m.out(r); sf.write(f'{O}/{k}.wav',y.T.astype('f4'),SR,subtype='PCM_16'); J_[k]=round(m.len,5); print(k,round(m.len,1),'秒 峰值',round(float(np.abs(y).max()),2),flush=True)
    json.dump(J_,open(O+'/music_len.json','w'))
