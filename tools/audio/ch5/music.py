"""第五章的曲子（Claude 作曲，2026-12-26）。主题「森林之歌」用 G 五声音阶（像日本民谣那样没有半音）；石琴那几段用《樱花》老民歌的音阶（A B C E F），跟孩子弹的三块石头不打架。
全部用算式合成：筝、尺八、弦乐、拨奏、木鱼、太鼓。《樱花》是日本江户时代的民歌，早就没有版权；其余旋律是自己写的。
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
def koto(m,d=2.6,v=1.,bend=0.,bright=.62):
    """筝：拨片一下很脆，音头微微往上滑一点再落稳，尾音长；bend = 压弦（半音）"""
    f=hz(m); L=int(d*SR); x=pluck(m,d,1.,bright,.9983 if m<72 else .9975); t=T(d)[:len(x)]
    if bend: s=np.interp(np.arange(len(x)),np.arange(len(x)),np.arange(len(x))); w=2**((bend*np.clip((t-.12)/.10,0,1)*np.exp(-np.maximum(t-.30,0)*0))/12); ph=np.cumsum(w); x=np.interp(np.minimum(ph,len(x)-1),np.arange(len(x)),x)
    c=bp(R.normal(size=int(.012*SR)),1800,8000)*np.exp(-T(.012)*300)*.22; y=x.copy(); y[:len(c)]+=c; y+=.10*np.sin(2*np.pi*f*2*t)*np.exp(-t*4.5)*.3; return fade(y*v*.95,.0008,.1)
def shaku(m,d,v=1.,scoop=.6):
    """尺八：气声重，起音从低一点滑上来，长音后半截颤"""
    f=hz(m); t=T(d+.16); e=np.minimum(1,t/.075)**1.2*np.where(t>d-.05,np.exp(-(t-d+.05)*11),1); vb=np.clip((t-.45)/.7,0,1)*.0085*np.sin(2*np.pi*4.7*t+R.uniform(0,6)); pit=1+vb-.030*scoop*np.exp(-t*20); ph=2*np.pi*np.cumsum(f*pit)/SR
    x=np.sin(ph)+.34*np.sin(2*ph+.5)+.12*np.sin(3*ph+.2)+.05*np.sin(4*ph); x*=1+.12*np.clip((t-.45)/.7,0,1)*np.sin(2*np.pi*4.7*t); n=R.normal(size=len(t)); br=bp(n,f*.9,min(9000,f*2.4))*.16+bp(n,2500,9000)*.05; at=bp(R.normal(size=len(t)),f*1.5,min(12000,f*6))*np.exp(-t*30)*.25; return fade((x*.18+br*.55+at)*e*v,.008,.06)
def taiko(v=1.,f=62,d=1.5): t=T(d); return fade((np.sin(2*np.pi*(f*t+f*.9*(1-np.exp(-t*26))/26))*np.exp(-t*4.2)*.62+np.sin(2*np.pi*f*1.59*t)*np.exp(-t*9)*.16+lp(R.normal(size=len(t)),900)*np.exp(-t*45)*.42)*v,.0015,.1)
def rim(v=1.): t=T(.12); return fade((np.sin(2*np.pi*820*t)*np.exp(-t*60)+bp(R.normal(size=len(t)),1500,5000)*np.exp(-t*120)*.7)*v*.22,.0008,.02)
def stonebar(m,d=1.6,v=1.): f=hz(m); t=T(d); return fade((np.sin(2*np.pi*f*t)*np.exp(-t*3.4)+.28*np.sin(2*np.pi*f*2.71*t)*np.exp(-t*9)+.12*np.sin(2*np.pi*f*5.15*t)*np.exp(-t*20)+bp(R.normal(size=len(t)),1500,6000)*np.exp(-t*180)*.3)*v*.27,.001,.08)
def marimba(m,d=.9,v=1.): f=hz(m); t=T(d); return fade((np.sin(2*np.pi*f*t)*np.exp(-t*6)+.25*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*20))*v*.34,.0015,.05)
CH={'G':'G2 D3 B3 D4','Em':'E2 B2 G3 B3','C':'C3 G3 C4 E4','D':'D3 A3 D4 F#4','Am7':'A2 E3 G3 C4','Bm':'B2 F#3 B3 D4','D7s':'D3 A3 C4 G4','G/B':'B2 G3 D4 G4','Cmaj':'C3 G3 B3 E4','Em7':'E2 B2 D4 G4','A7':'A2 E3 G3 C#4','D/F#':'F#2 D3 A3 D4','Gadd':'G2 D3 A3 B3','Cadd':'C3 G3 D4 E4',
 'Am':'A2 E3 A3 C4','F':'F2 C3 A3 C4','Fm7':'F2 C3 A3 E4','Es':'E2 B2 E3 A3','E':'E2 B2 E3 B3','Dm':'D3 A3 D4 F4','Am9':'A2 E3 B3 C4','A':'A2 E3 A3 C#4'}
ch=lambda n:[nt(x) for x in CH[n].split()]; Pn=lambda i,a=.5:a*np.sin(i*2.39)
TA='D5:1 E5:1 G5:2 | E5:1 D5:1 B4:2 | A4:1 B4:1 D5:1.5 E5:.5 | D5:4 | D5:1 E5:1 G5:1.5 A5:.5 | B5:2 A5:1 G5:1 | E5:1 G5:1 A5:1 E5:1 | G5:4'
TB='B5:2 A5:1 G5:1 | A5:1 E5:1 D5:2 | G5:1.5 E5:.5 D5:1 B4:1 | A4:4 | C5:1 E5:1 G5:2 | B4:1 D5:1 G5:2 | A5:1 G5:1 E5:1 A5:1 | D5:4'
HA='G Em Am7 D G Em7 Cadd G'.split(); HB='Em Bm C D C G/B Am7 D7s'.split()
SAK='A4:1 A4:1 B4:2 | A4:1 A4:1 B4:2 | A4:1 B4:1 C5:1 B4:1 | A4:1 B4:.5 A4:.5 F4:2 | E4:1 C4:1 E4:1 F4:1 | E4:1 E4:.5 C4:.5 B3:2 | A4:1 B4:1 C5:1 B4:1 | A4:1 B4:.5 A4:.5 F4:2 | E4:1 C4:1 E4:1 F4:1 | E4:1 E4:.5 C4:.5 B3:2 | A4:1 A4:1 B4:2 | A4:1 A4:1 B4:2 | E4:1 F4:1 B4:.5 A4:.5 F4:1 | E4:4'
def kpat(m,n,t,q,v=1.,pat=(0,2,3,2,1,2,3,2),pan=-.3):
    for k,p in enumerate(pat): m.add(koto(n[p]+(12 if p else 0),2.2,(.62 if k%4==0 else .40)*v),t+k*.5*q+R.normal(0,.006),pan+.07*(k%4))
def mel(m,txt,b0,q,f):
    for x,b,d in seq(txt)[0]: f(x,(b0*4+b)*q,d*q)
def path():
    """樱花小路：筝轻轻走着，尺八唱森林之歌，春天上午的好心情"""
    q=60/86; bars=HA+HA+HB+HA; m=Mix(len(bars)*4*q,.34,2.8); m.len=len(bars)*4*q
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); kpat(m,n,t,q,1.); m.add(bass(n[0],3*q,.42),t); m.add(bass(n[1],1.*q,.22),t+3*q)
        for x in n[1:]: m.add(strings(x+12,4*q,.40 if i<8 else .52,1.0,1.3,1600),t,Pn(x),1.2)
        if i>=8:
            for k in(1,3): m.add(pizz(n[2]+12,.4,.34),t+k*q,.35)
        if i>=16 and i%2==1: m.add(rim(.30),t+3.5*q,.5,.8)
        if i%8==7: m.add(koto(n[0]+24,2.4,.4),t+3*q,.4); m.add(koto(n[1]+24,2.4,.34),t+3.33*q,.45); m.add(koto(n[2]+24,2.4,.30),t+3.66*q,.5)
    mel(m,TA,0,q,lambda x,t,d:m.add(koto(x+0,2.6,.80),t,.12,1.2)); mel(m,TA,8,q,lambda x,t,d:m.add(shaku(x,d*.95,.64),t,-.12,1.3))
    mel(m,TB,16,q,lambda x,t,d:(m.add(shaku(x,d*.95,.60),t,-.12,1.3),m.add(koto(x,2.4,.34),t+.01,.3,1.2))); mel(m,TA,24,q,lambda x,t,d:(m.add(koto(x+12 if x<74 else x,2.6,.50),t,.2,1.3),m.add(strings(x,d*.98,1.0,.22,.7,2600),t,-.25,1.1)))
    return m
def mist():
    """雾林：很空，低低的弦乐和远处的尺八，留出地方听风铃；没有任何像铃铛的声音"""
    q=60/58; bars='Em7 Cmaj Am7 D7s Em7 Cmaj Gadd D7s'.split(); m=Mix(len(bars)*4*q,.52,4.); m.len=len(bars)*4*q
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); m.add(bass(n[0],3.4*q,.30),t)
        for x in n: m.add(strings(x,4*q,.62,1.8,2.,900),t,Pn(x,.7),1.4)
        if i%2==0: m.add(koto(n[1],3.4,.34,bright=.25),t+1*q,-.35,1.6); m.add(koto(n[2],3.4,.26,bright=.25),t+2.5*q,.3,1.6)
    for x,b,d in seq('r:4 | r:2 D4:1 E4:1 | G4:3 E4:1 | D4:3 r:1 | r:4 | r:2 E4:1 G4:1 | A4:2 G4:1 E4:1 | D4:4')[0]: m.add(shaku(x,d*q*.95,.40,1.),b*q,.25,1.9)
    return m
def book():
    """羊皮书：猜谜，拨奏和木琴你一句我一句，单簧管在想事情"""
    q=60/92; bars='Em Em Am7 Em C G/B Am7 D7s Em Bm C G Am7 Em C D7s'.split(); m=Mix(len(bars)*4*q,.26,2.2); m.len=len(bars)*4*q
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c)
        for k,(p,v) in enumerate(((0,.8),(2,.4),(1,.6),(2,.4))): m.add(pizz(n[p]+(12 if p>1 else 0),.5,v),t+k*q,-.25+.1*k)
        m.add(marimba(n[3]+12,.8,.40),t+1.5*q,.4,1.1); m.add(marimba(n[2]+12,.8,.34),t+3.5*q,.45,1.1); m.add(block(.26,700),t+2.5*q,-.5,.8)
        for x in n[1:]: m.add(strings(x+12,4*q,.30,1.,1.1,1300),t,Pn(x),1.1)
    K='E4:.5 G4:.5 B4:1 r:.5 A4:.5 G4:1 | A4:1 B4:2 r:1 | C5:.5 B4:.5 A4:1 G4:1 A4:1 | B4:3 r:1 | E5:.5 D5:.5 B4:1 G4:1 A4:1 | B4:1 D5:2 r:1 | C5:.5 B4:.5 A4:.5 G4:.5 A4:1 E4:1 | D4:3 r:1'
    K2='E4:.5 G4:.5 B4:1 E5:1 D5:1 | B4:1 F#4:2 r:1 | G4:1 E4:.5 G4:.5 C5:1 B4:1 | D5:3 r:1 | C5:1 A4:1 E4:1 G4:1 | B4:2 G4:1 E4:1 | G4:.5 A4:.5 B4:1 A4:1 G4:1 | A4:3 r:1'
    mel(m,K,0,q,lambda x,t,d:m.add(clar(x,d*.88,.70),t,.08,1.1)); mel(m,K2,8,q,lambda x,t,d:(m.add(clar(x,d*.88,.62),t,.08,1.1),m.add(koto(x+12,1.8,.24),t+.02,-.3,1.3)))
    return m
def tiptoe():
    """轻轻走：小兽在睡觉，拨奏踮着脚，音量小，常常停下来听一听"""
    q=60/80; bars='G G C G Em Am7 D7s G  Em Bm C G Am7 G/B C D7s'.split(); m=Mix(len(bars)*4*q,.28,2.4); m.len=len(bars)*4*q
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); m.add(pizz(n[0],.6,.75),t,-.2); m.add(pizz(n[2]+12,.4,.36),t+1*q,.2); m.add(pizz(n[1],.5,.50),t+2*q,-.15)
        if i%4!=3: m.add(pizz(n[3]+12,.4,.34),t+3*q,.25)
        m.add(block(.20,860),t+1.5*q,.5,.8)
        for x in n[1:]: m.add(strings(x+12,4*q,.24,1.2,1.3,1200),t,Pn(x),1.2)
    K='D5:.5 r:.5 E5:.5 r:.5 G5:1 r:1 | E5:.5 r:.5 D5:.5 r:.5 B4:1 r:1 | C5:.5 r:.5 E5:.5 r:.5 G5:.5 E5:.5 C5:1 | D5:2 r:2 | G5:.5 r:.5 E5:.5 r:.5 D5:1 B4:1 | A4:.5 B4:.5 C5:1 A4:1 r:1 | D5:.5 r:.5 E5:.5 r:.5 A4:1 B4:1 | G4:2 r:2'
    K2='B4:1 E5:1 G5:1 r:1 | F#5:1 D5:1 B4:1 r:1 | E5:.5 G5:.5 E5:1 C5:1 r:1 | D5:2 B4:1 r:1 | C5:1 E5:1 A5:1 r:1 | G5:1 D5:1 B4:1 r:1 | E5:.5 D5:.5 C5:1 E5:1 r:1 | D5:2 r:2'
    mel(m,K,0,q,lambda x,t,d:m.add(koto(x,1.4,.50,bright=.4),t,.1,1.2)); mel(m,K2,8,q,lambda x,t,d:(m.add(clar(x-12,d*.7,.46),t,-.1,1.2),m.add(koto(x,1.4,.30,bright=.35),t,.2,1.2)))
    return m
def stones():
    """石琴边和花瓣路：没有拍子的底子（A 小调色彩），孩子弹的 A、B、C 放上去都好听"""
    q=60/50; bars='Am9 Fm7 Am9 Es Am9 Fm7 Dm Es'.split(); m=Mix(len(bars)*4*q,.50,4.); m.len=len(bars)*4*q
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); m.add(bass(n[0],3.6*q,.32),t)
        for x in n: m.add(strings(x,4*q,.58,1.9,2.2,1100),t,Pn(x,.6),1.4)
        for x in n[2:]: m.add(strings(x+12,4*q,.30,2.2,2.2,1500),t,-Pn(x,.6),1.5)
        for k,p in enumerate((1,2,3)): m.add(harp(n[p]+12,3.4,.22),t+(1+k*.62)*q+R.normal(0,.03),-.3+.25*k,1.6)
    for x,b,d in seq('r:4 | r:1 E4:2 F4:1 | E4:4 | r:4 | r:4 | r:1 A4:2 F4:1 | E4:1 F4:1 E4:2 | r:4')[0]: m.add(shaku(x,d*q*.95,.26,.8),b*q,.3,2.)
    return m
def belly():
    """大鼓肚兽：圆滚滚的低音单簧管迈着大步，拨奏跟在后面偷笑"""
    q=60/107; bars='G G C G Em Am7 D7s D7s G G C G/B Am7 D7s G G'.split(); m=Mix(len(bars)*4*q,.20,1.7); m.len=len(bars)*4*q
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c)
        for k in range(4): m.add(pizz(n[0] if k%2==0 else n[1],.45,.85),t+k*q,-.2); m.add(pizz(n[2]+12,.3,.42),t+(k+.5)*q,.28); m.add(pizz(n[3]+12,.3,.38),t+(k+.5)*q,.36)
        for k,v in((1.5,.4),(3.5,.5)): m.add(block(v*.6,620),t+k*q,-.5,.6)
        for k in range(8): m.add(shaker(.40 if k%2 else .18,.06),t+k*.5*q,.5,.4)
    K='G3:1 r:.5 G3:.5 B3:1 D4:1 | E4:1.5 D4:.5 B3:1 r:1 | C4:1 r:.5 C4:.5 E4:1 G4:1 | D4:3 r:1 | E4:1 r:.5 B3:.5 G3:1 B3:1 | A3:1 C4:1 E4:1 r:1 | D4:.5 E4:.5 D4:.5 B3:.5 A3:1 B3:1 | A3:3 r:1'
    K2='G3:1 r:.5 G3:.5 B3:1 D4:1 | G4:1.5 E4:.5 D4:1 r:1 | C4:1 E4:.5 G4:.5 E4:1 C4:1 | D4:1 B3:1 G3:1 r:1 | A3:1 C4:1 E4:1 G4:1 | A4:1 E4:1 D4:1 A3:1 | G3:1 r:1 B3:.5 D4:.5 G4:1 | G3:2 r:2'
    for b0,k in((0,K),(8,K2)): mel(m,k,b0,q,lambda x,t,d:(m.add(clar(x-0,d*.72,1.05),t,0,.9),m.add(marimba(x+12,.7,.34),t,.35,1.1)))
    return m
def finale():
    """森林之歌：先是《樱花》的头两句，尺八和筝；然后主题一层层打开，弦乐、太鼓都进来，最后慢慢静下来"""
    q=60/80; m=Mix((14+8+8+8+8+2)*4*q,.42,3.6); m.len=(14+8+8+8+8+2)*4*q
    for i,c in enumerate('Am Am Am9 F Am E Am9 F Am E Am Am Dm E'.split()):
        t=i*4*q; n=ch(c); L=.30+.03*i
        for x in n[1:]: m.add(strings(x+12,4*q,L,1.1,1.4,1500),t,Pn(x),1.2)
        for k,p in enumerate((0,1,2,3)): m.add(koto(n[p]+12*(p>0),2.8,.46),t+k*q*.5,-.35+.12*k,1.2)
        m.add(bass(n[0],3*q,.40),t); 
        if i in(0,4,8,12): m.add(taiko(.34),t,0,1.2)
    mel(m,SAK,0,q,lambda x,t,d:(m.add(shaku(x+(12 if x<60 else 0)*0,d*.96,.66),t,-.12,1.4),m.add(koto(x+12,2.6,.30),t+.012,.3,1.3)))
    bars=HA+HA+HB+HA
    for i,c in enumerate(bars):
        t=(14+i)*4*q; n=ch(c); L=i//8; kpat(m,n,t,q,.95); m.add(bass(n[0],3.4*q,.52),t)
        for x in n[1:]: m.add(strings(x+12,4*q,.50+.14*min(L,2)-(.18 if L==3 else 0),.8,1.2,1700+450*min(L,2)),t,Pn(x),1.2)
        if L in(1,2): m.add(taiko(.62),t,0,1.1); m.add(taiko(.34,82,1.),t+2.5*q,.1,1.); m.add(taiko(.42,82,1.),t+3*q,.1,1.); [m.add(rim(.28 if k%2 else .16),t+k*.5*q,.5,.8) for k in range(8)]
        if i in(7,15): m.add(swell(3*q,1.),t+1*q,0,.9)
        if L>=1: m.add(glock(n[3]+24,2.8,.13),t+2*q,.6,1.8)
    mel(m,TA,14,q,lambda x,t,d:(m.add(koto(x,2.8,.74),t,.12,1.3),m.add(stonebar(x+12,1.8,.18),t,-.4,1.4)))
    mel(m,TA,22,q,lambda x,t,d:(m.add(shaku(x,d*.96,.66),t,-.12,1.3),m.add(strings(x,d*.98,1.2,.25,.8,2800),t,.2,1.1)))
    mel(m,TB,30,q,lambda x,t,d:(m.add(strings(x,d*.98,1.5,.22,.8,3200),t,-.2,1.1),m.add(strings(x+12,d*.98,.55,.25,.8,3600),t,.3,1.2),m.add(shaku(x,d*.96,.50),t,.05,1.3),m.add(koto(x+12,2.4,.30),t,.35,1.3)))
    mel(m,TA,38,q,lambda x,t,d:(m.add(koto(x+12 if x<74 else x,2.8,.56),t,.2,1.4),m.add(shaku(x,d*.96,.40),t,-.2,1.5)))
    n=ch('Gadd'); t=46*4*q
    for k,x in enumerate((n[0],n[1],n[2]+12,n[3]+12,n[1]+24,n[3]+24)): m.add(koto(x,4.,.50-.04*k),t+k*.16,-.4+.15*k,1.5)
    for x in n: m.add(strings(x+12,7*q,.40,1.2,2.4,1500),t,Pn(x),1.3)
    return m
def race():
    """捉迷藏似的小跑（支线备用）和「猜一猜」时的轻快小曲：筝和木鱼"""
    q=60/126; bars='G G C D G Em Am7 D C G/B Am7 G Em Am7 D7s G'.split(); m=Mix(len(bars)*4*q,.20,1.6); m.len=len(bars)*4*q
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c)
        for k in range(4): m.add(pizz(n[0] if k%2==0 else n[1],.4,.8),t+k*q,-.2); m.add(koto(n[2+(k%2)]+12,.9,.34),t+(k+.5)*q,.3)
        for k,v in((0,.5),(1.5,.4),(2.5,.45),(3,.4)): m.add(block(v*.6,980 if v>.45 else 760),t+k*q,-.5,.6)
        for k in range(8): m.add(shaker(.5 if k%2 else .2,.06),t+k*.5*q,.5,.4)
    K='D5:.5 E5:.5 G5:1 E5:.5 G5:.5 A5:1 | B5:.5 A5:.5 G5:1 D5:1 r:1 | E5:.5 G5:.5 C6:1 B5:.5 A5:.5 G5:1 | A5:2 D5:1 r:1 | D5:.5 E5:.5 G5:1 B5:1 A5:1 | G5:.5 E5:.5 D5:1 B4:1 r:1 | C5:.5 E5:.5 A5:1 G5:.5 E5:.5 C5:1 | D5:2 A5:1 r:1 | G5:1 E5:.5 G5:.5 C6:1 G5:1 | B5:1 G5:.5 B5:.5 D6:1 B5:1 | A5:.5 G5:.5 E5:.5 G5:.5 A5:1 C6:1 | B5:2 G5:1 r:1 | E5:.5 G5:.5 B5:1 A5:1 G5:1 | A5:.5 G5:.5 E5:1 C5:1 E5:1 | D5:.5 E5:.5 G5:.5 A5:.5 B5:1 A5:1 | G5:2 r:2'
    mel(m,K,0,q,lambda x,t,d:(m.add(koto(x,1.4,.66),t,.12,1.1),m.add(clar(x-12,d*.6,.40),t,-.2,.9))); return m
ALL=dict(path=(path,-23),mist=(mist,-28),book=(book,-24.5),tiptoe=(tiptoe,-26.5),stones=(stones,-27),belly=(belly,-23.5),finale=(finale,-21.5),race=(race,-23))
if __name__=='__main__':
    O=sys.argv[1]; os.makedirs(O,exist_ok=True); only=sys.argv[2].split(',') if len(sys.argv)>2 else ALL; J=json.load(open(O+'/music_len.json')) if os.path.exists(O+'/music_len.json') else {}
    for k in only:
        f,r=ALL[k]; m=f(); y=m.out(r); sf.write(f'{O}/{k}.wav',y.T.astype('f4'),SR,subtype='PCM_16'); J[k]=round(m.len,5); print(k,round(m.len,1),'秒 峰值',round(float(np.abs(y).max()),2),flush=True)
    json.dump(J,open(O+'/music_len.json','w'))
