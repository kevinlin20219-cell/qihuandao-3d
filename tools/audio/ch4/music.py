"""第四章八首曲子（Claude 作曲，2026-12-26）。同一个主题「温室的歌」（F 大调）变着用：它就是机器人只听得懂的那首、大家一起唱的歌。
乐器和混响借用 ../ch3/synth.py；这里多了木琴、拇指琴、哼唱。用法：python3 music.py 输出目录 [只做哪几首]"""
import sys, json, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ch3'))
from synth import *
import soundfile as sf
N={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
nt=lambda s:N[s[:-1]]+12*(int(s[-1])+1)
def seq(txt):
    t=0; o=[]
    for w in txt.split():
        a,b=w.split(':'); b=float(b)
        if a!='r': o.append((nt(a),t,b))
        t+=b
    return o
def marimba(m,d=1.1,v=1.,hard=.5):
    f=hz(m); t=T(d); k=3.2+max(0,m-60)*.10; x=np.sin(2*np.pi*f*t)*np.exp(-t*k)+.26*hard*2*np.sin(2*np.pi*f*3.93*t+.2)*np.exp(-t*k*3.2)+.07*hard*2*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*k*7)
    c=lp(R.normal(size=int(.018*SR)),2600)*np.exp(-T(.018)*260)*.22; x[:len(c)]+=c; return fade(x*v*.34,.0015,.05)
def kalimba(m,d=1.6,v=1.):
    f=hz(m); t=T(d); x=np.sin(2*np.pi*f*t)*np.exp(-t*3.1)+.18*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*5)+.12*np.sin(2*np.pi*f*5.9*t)*np.exp(-t*16); return fade((x+bp(R.normal(size=len(t)),1800,5200)*np.exp(-t*150)*.10)*v*.30,.001,.06)
def hum(m,d,v=1.,n=3,seed=0):
    """闭着嘴哼：几个人各差一点点音高，低频为主，带一点气声"""
    f=hz(m); t=T(d+.28); e=np.minimum(1,t/.10)**1.2*np.where(t>d,np.clip(1-(t-d)/.28,0,1)**1.6,1); y=np.zeros(len(t)); q=np.random.default_rng(seed*97+m)
    for k in range(n):
        vb=.0042*np.clip((t-.22)/.4,0,1)*np.sin(2*np.pi*(4.9+q.uniform(0,.8))*t+q.uniform(0,6)); g=f*2**(q.normal(0,7)/1200)*(1+vb-.018*np.exp(-t*20)); p=2*np.pi*np.cumsum(g)/SR+q.uniform(0,6)
        y+=np.sin(p)+.42*np.sin(2*p+.3)+.13*np.sin(3*p)+.05*np.sin(4*p)
    return fade(lp(y/n,1500)*e*v*.26+bp(R.normal(size=len(t)),500,1500)*e*v*.006,.02,.06)
CH={'F':'F2 C3 A3 F4','F/A':'A2 C3 F3 A3','Dm7':'D3 A3 C4 F4','Dm':'D3 A3 D4 F4','Bb':'A#2 F3 A#3 D4','C7':'C3 G3 A#3 E4','C7s':'C3 G3 A#3 F4','Gm7':'G2 D3 A#3 F4','Am':'A2 E3 A3 C4','C':'C3 G3 C4 E4','A7':'A2 E3 G3 C#4','Gm':'G2 D3 G3 A#3','Eb':'D#3 A#3 D#4 G4','Bbm':'A#2 F3 A#3 C#4','D7':'D3 A3 C4 F#4','E7':'E2 B2 G#3 D4'}
ch=lambda n:[nt(x) for x in CH[n].split()]
T1='A4:1 C5:1 F5:1.5 E5:.5  D5:1 C5:1 A4:2  A#4:1 D5:1 F5:1.5 D5:.5  C5:3 r:1  A4:1 C5:1 F5:1.5 G5:.5  A5:1 G5:.5 F5:.5 D5:2  C5:1 D5:.5 F5:.5 A5:1 G5:1  F5:3 r:1'
T2='A5:1.5 G5:.5 F5:1 A5:1  G5:1.5 F5:.5 D5:2  F5:1 E5:.5 D5:.5 C5:1 A4:1  G4:3 r:1  A#4:1 C5:.5 D5:.5 F5:1 D5:1  C5:1 A4:1 C5:2  D5:1 E5:.5 F5:.5 G5:1 E5:1  F5:3 r:1'
H1='F Dm7 Bb C7 F Dm7 C7s F'.split(); H2='Dm Bb F/A C7 Bb F/A C7 F'.split()
P=lambda i,a=.5:a*np.sin(i*2.39)
J=lambda s=.006:R.normal(0,s)
def pad(m,n,t,d,v=.45,cut=1500): [m.add(strings(x+12,d,v,.8,1.1,cut),t,P(x),1.1) for x in n[1:]]
def mk(bars,q,beats=4,wet=.32,room=2.6): m=Mix(len(bars)*beats*q,wet,room); m.len=len(bars)*beats*q; return m
def yard():
    """门口：早上的木琴，一蹦一蹦，长笛唱主题"""
    q=60/100; bars=H1+H1+H2+H1; m=mk(bars,q,wet=.28)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); L=1 if i>=8 else 0
        for k,p in enumerate([0,2,1,3,2,3,1,2]): m.add(marimba(n[p]+12,1.,.72 if k in(0,3,6) else .42),t+k*.5*q+J(),-.35+.09*k)
        m.add(bass(n[0]+(12 if n[0]<41 else 0),1.4*q,.42),t); m.add(pizz(n[1],.5,.5),t+2*q)
        for k in range(8): m.add(shaker(.42 if k%2 else .2),t+k*.5*q,.45,.4)
        if L: pad(m,n,t,4*q,.34)
        if i%4==3: m.add(glock(n[3]+24,2.,.14),t+3*q,.6,1.7)
    for b0,mel,ins in((0,T1,'k'),(8,T1,'f'),(16,T2,'fk'),(24,T1,'fk')):
        for x,b,d in seq(mel):
            at=(b0*4+b)*q+J(.007)
            if 'f' in ins: m.add(flute(x+(0 if x>75 else 12 if b0==24 and x<72 else 0),d*q*.92,.52),at,-.1,1.1)
            if 'k' in ins: m.add(kalimba(x+12,1.6,.50 if ins=='k' else .26),at,.25,1.3)
    return m
def garden():
    """花圃：水里的木琴，一滴一滴；单簧管想主意"""
    q=60/88; bars='Dm7 Dm7 Bb Bb F/A F/A C7s C7 Dm7 Dm7 Gm7 Gm7 Bb C7 F F Bb F/A Gm7 Dm7 Bb F/A C7s C7'.split(); m=mk(bars,q,wet=.36,room=3.)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c)
        for k,p in enumerate([0,1,2,1,3,1,2,1]): m.add(marimba(n[p]+(12 if p else 0),1.2,.62 if k%4==0 else .36,.3),t+k*.5*q+J(),-.4+.1*k)
        m.add(bass(n[0],2.4*q,.40),t)
        for k in(1.25,2.75): m.add(kalimba(n[3]+(12 if (i+int(k))%3 else 24),1.6,.22),t+k*q+J(.02),P(i*3+k,.8),1.8)     # 水滴
        for k in(1,3): m.add(block(.20,1180 if k==1 else 980),t+k*q,-.5,.8)
        if i>=8: pad(m,n,t,4*q,.36,1300)
    G='r:1 A4:.5 C5:.5 D5:1 F5:1  E5:.5 D5:.5 C5:1 A4:2  r:1 A#4:.5 C5:.5 D5:1.5 C5:.5  D5:3 r:1  r:1 C5:.5 D5:.5 F5:1 G5:1  A5:1 G5:.5 F5:.5 G5:2  F5:1 D5:1 C5:1 D5:1  C5:3 r:1'
    G2='A5:1.5 G5:.5 F5:1 D5:1  F5:1 E5:.5 D5:.5 A4:2  A#4:1 D5:1 G5:1.5 F5:.5  D5:3 r:1  F5:1 G5:.5 F5:.5 D5:1 A#4:1  C5:1 D5:1 E5:1 G5:1  F5:3 r:1  r:4'
    for b0,mel,ins in((0,G,'c'),(8,G2,'c'),(16,T2,'f')):
        for x,b,d in seq(mel):
            at=(b0*4+b)*q
            if ins=='c': m.add(clar(x,d*q*.86,.62),at,.12,1.1)
            else: m.add(flute(x,d*q*.93,.42),at,-.15,1.3); m.add(kalimba(x+12,1.8,.24),at,.35,1.6)
    return m
def seed():
    """种子：八音盒和竖琴，很轻很慢，像怕吵醒它"""
    q=60/66; bars=H1+H2+H1; m=mk(bars,q,wet=.44,room=3.4)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c)
        for k,p in enumerate([0,1,2,3,2,1]): m.add(harp(n[p]+(12 if p else 0),3.,.46 if k else .60),t+k*.5*q+J(.008),-.3+.12*k)
        pad(m,n,t,4*q,.50,1200); m.add(bass(n[0]+(12 if n[0]<41 else 0),3*q,.28),t)
    for b0,mel,ins in((0,T1,'s'),(8,T2,'sf'),(16,T1,'sh')):
        for x,b,d in seq(mel):
            at=(b0*4+b)*q+J(.01); m.add(celesta(x+12,2.8,.50),at,.18,1.4)
            if 'f' in ins: m.add(flute(x,d*q*.95,.28),at,-.2,1.3)
            if 'h' in ins: m.add(hum(x-12,d*q*.95,.40,2,1),at,-.05,1.2)
    return m
def flower():
    """喷嚏花：憋气、憋气——阿嚏！低音单簧管一扭一扭，每四小节打一个喷嚏"""
    q=60/126; bars='F F C7 C7 Gm7 C7 F F Bb Bb F/A D7 Gm7 C7 F F Dm Dm Am Am Bb C7 F F'.split(); m=mk(bars,q,wet=.20,room=1.7)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c)
        for k,(p,v) in enumerate([(0,1.),(3,.5),(1,.8),(3,.5)]): m.add(pizz(n[p]+(12 if p==3 else 0),.45,v),t+k*q,-.25+.15*k)
        for k in range(4): m.add(marimba(n[2]+12,.5,.42,.8),t+(k+.5)*q,.3); m.add(marimba(n[3]+12,.5,.36,.8),t+(k+.5)*q,.4)
        for k in range(8): m.add(shaker(.6 if k%2 else .25,.06),t+k*.5*q,.5,.3)
        m.add(block(.4,760),t+3.5*q,-.55,.6)
        if i%8==7: m.add(swell(1.6*q,1.6),t+2*q,0,.6); m.add(timp(41,1.2,.5),t+3.6*q); m.add(glock(89,1.4,.3),t+3.62*q,.3,1.4)
    A='C5:.5 F5:.5 A5:.5 r:.5 A5:.5 G5:.5 F5:1  D5:.5 F5:.5 A5:.5 r:.5 G5:1 r:1  E5:.5 G5:.5 A#5:.5 r:.5 A#5:.5 A5:.5 G5:1  C5:.5 E5:.5 G5:.5 r:.5 E5:1 r:1  D5:.5 F5:.5 G5:.5 A#5:.5 A5:.5 G5:.5 F5:.5 D5:.5  E5:.5 G5:.5 A5:.5 G5:.5 E5:.5 D5:.5 C5:1  F5:.5 r:.5 A5:.5 r:.5 C6:1 A5:1  F5:2 r:2'
    B='D5:.5 D5:.5 F5:1 A#5:1 A5:.5 G5:.5  F5:.5 D5:.5 F5:1 D5:1 r:1  C5:.5 C5:.5 F5:1 A5:1 G5:.5 F5:.5  F#5:.5 A5:.5 C6:1 A5:1 r:1  G5:.5 A#5:.5 A5:.5 G5:.5 F5:1 D5:1  E5:.5 G5:.5 F5:.5 E5:.5 D5:1 C5:1  F5:.5 A5:.5 C6:.5 A5:.5 F5:1 C5:1  F5:2 r:2'
    C='D4:1 F4:.5 A4:.5 D5:1 r:1  C5:.5 A4:.5 F4:.5 A4:.5 D4:1 r:1  A4:1 C5:.5 E5:.5 A5:1 r:1  G5:.5 E5:.5 C5:.5 E5:.5 A4:1 r:1  D5:1 F5:1 A#5:1 F5:1  E5:1 G5:1 A#5:1 G5:1  A5:.5 F5:.5 C5:.5 F5:.5 A5:1 C6:1  F5:2 r:2'
    for b0,mel,k in((0,A,0),(8,B,1),(16,C,0)):
        for x,b,d in seq(mel):
            at=(b0*4+b)*q; m.add(clar(x-(12 if k==0 and b0==16 else 0),d*q*.62,.66),at,-.1,.9)
            if k or b0==0: m.add(marimba(x+12,.7,.34,.9),at,.3,1.1)
    return m
def robot():
    """老机器人乱喷水：齿轮声打拍子，低音木琴转圈圈，有点急但不吓人"""
    q=60/112; bars='Dm Dm Bb Bb Gm Gm A7 A7 Dm Dm F F Gm Bb A7 A7 Bb C Dm Dm Gm A7 Dm Dm'.split(); m=mk(bars,q,wet=.20,room=1.8)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c)
        for k,p in enumerate([0,2,0,3,0,2,1,3]): m.add(marimba(n[p]+(0 if p==0 and n[0]>42 else 12),.7,.80 if p==0 else .44,.9),t+k*.5*q+J(.003),-.3+.08*k)
        for k in range(8): m.add(tick(.75 if k%2==0 else .45,k%4==0),t+k*.5*q,.5 if k%2 else -.5,.5)
        for k in(0,2): x=lp(R.normal(size=int(.12*SR)),900)*np.exp(-T(.12)*34)*.32; m.add(x,t+k*q,0,.5)                          # 活塞
        if i%2: m.add(block(.35,520),t+3*q,.35,.6); m.add(block(.3,640),t+3.5*q,.45,.6)
        m.add(bass(n[0],q*.9,.55),t); m.add(bass(n[0],q*.6,.4),t+2.5*q)
        if i>=16: pad(m,n,t,4*q,.40,1500)
    A='D4:.5 F4:.5 A4:1 G#4:.5 A4:.5 F4:1  D4:1 A4:1 D5:1 r:1  D4:.5 F4:.5 A#4:1 A4:.5 A#4:.5 F4:1  D5:2 r:2  G4:.5 A#4:.5 D5:1 C#5:.5 D5:.5 A#4:1  G4:1 A#4:1 D5:1 r:1  C#5:.5 D5:.5 E5:1 G5:1 E5:1  C#5:2 A4:2'
    B='D5:1 F5:.5 E5:.5 D5:1 A4:1  D5:2 F5:2  C5:1 F5:.5 G5:.5 A5:1 F5:1  C5:3 r:1  A#4:1 D5:.5 F5:.5 G5:1 D5:1  F5:1 D5:1 A#4:2  E5:1 C#5:1 E5:1 G5:1  A5:3 r:1'
    C='F5:1 D5:.5 F5:.5 A#5:1.5 A5:.5  G5:1 E5:1 C5:2  D5:1 F5:.5 E5:.5 D5:1 A4:1  D5:3 r:1  A#4:1 D5:1 G5:1 A#5:1  A5:1 G5:1 E5:1 C#5:1  D5:3 r:1  r:4'
    for b0,mel in((0,A),(8,B),(16,C)):
        for x,b,d in seq(mel): m.add(clar(x,d*q*.78,.74),(b0*4+b)*q,.05,.9)
    return m
def belly():
    """机器人肚子里：很空，只有心跳、滴答和远远的回声。北北的哼唱是另外一层（音效 hum_loop），歌停它就停"""
    q=60/80; bars='F F Dm7 Dm7 Bb Bb C7s C7s'.split()*2; m=mk(bars,q,wet=.50,room=3.4)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c)
        for k in(0,2): m.add(timp(41 if n[0]%12!=0 else 36,.9,.30),t+k*q); m.add(timp(41 if n[0]%12!=0 else 36,.7,.18),t+(k+.33)*q)
        for k in range(4): m.add(tick(.5,k%2==0),t+k*q,.6 if k%2 else -.6,.9)
        for x in n[1:3]: m.add(strings(x+12,4*q,.40,1.6,1.6,900),t,P(x),1.4)
        m.add(kalimba(n[3]+12,2.2,.16),t+(1.5 if i%2 else 2.5)*q,P(i,.8),2.2)
        if i%4==3: m.add(marimba(n[1],1.6,.30,.2),t+3*q,-.4,1.8)
    return m
def finale():
    """一起唱：先一个人哼，再两个人，最后大家一起，木琴、弦乐、钟琴都来"""
    q=60/84; bars=H1+H2+H1+H2+H1; m=mk(bars,q,wet=.42,room=3.4)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); L=i//8
        for k,p in enumerate([0,1,2,3,2,3,1,2]): m.add((harp if L<1 else marimba)(n[p]+(12 if p else 0),1.8 if L<1 else 1.1,.50 if k%4==0 else .32),t+k*.5*q+J(),-.35+.1*k)
        if L>=1: pad(m,n,t,4*q,.38+.12*min(L,3),1500+350*L)
        m.add(bass(n[0]+(12 if n[0]<41 else 0),2.8*q,.46),t)
        if L>=2:
            for k in range(8): m.add(shaker(.34 if k%2 else .16),t+k*.5*q,.5,.5)
            if i%2==0: m.add(glock(n[3]+24,2.6,.13),t+2*q,.6,1.7)
        if i in(15,23): m.add(swell(2*q,1.),t+2*q,0,.9)
        if L==3 and i%4==0: m.add(timp(n[0] if n[0]>=40 else n[0]+12,2.2,.38),t)
    for b0,mel,L in((0,T1,0),(8,T2,1),(16,T1,2),(24,T2,3),(32,T1,1)):
        for x,b,d in seq(mel):
            at=(b0*4+b)*q+J(.008); m.add(hum(x-12,d*q*.96,.85 if L<3 else .7,[1,2,4,5][L],L),at,-.05,1.2)
            if L>=1: m.add(hum(x,d*q*.95,.34,[0,2,3,3][L] or 1,L+5),at,.25,1.3)
            if L>=2: m.add(flute(x,d*q*.94,.30),at,-.3,1.2); m.add(celesta(x+12,2.4,.34),at,.35,1.5)
            if L>=3: m.add(strings(x,d*q*.97,1.0,.25,.8,2800),at,-.2,1.1)
    return m
def dome():
    """穹顶三连弹：一次比一次高，跑起来的木琴"""
    q=60/144; bars='F F Bb C7 Dm Bb C7 C7 F F/A Bb D7 Gm7 C7 F F'.split(); m=mk(bars,q,wet=.18,room=1.6)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c)
        for k,p in enumerate([0,2,1,3,2,3,1,3]): m.add(marimba(n[p]+12,.6,.68 if k%3==0 else .42,.9),t+k*.5*q,-.35+.1*k)
        for k in range(4): m.add(pizz(n[0] if k%2==0 else n[1],.4,.85),t+k*q,-.1)
        for k in range(16): m.add(shaker(.7 if k%4==2 else .3,.05),t+k*.25*q,.5,.3)
        m.add(bass(n[0],q*.8,.55),t)
        if i%8==7: m.add(swell(3*q,1.3),t+q,0,.6)
    for x,b,d in seq('F5:.5 A5:.5 C6:1 A5:.5 C6:.5 F6:1  E6:.5 C6:.5 A5:1 F5:1 r:1  D5:.5 F5:.5 A#5:1 F5:.5 A#5:.5 D6:1  C6:.5 A#5:.5 G5:1 E5:1 r:1  D5:.5 F5:.5 A5:1 D6:1 A5:1  A#5:.5 A5:.5 G5:.5 F5:.5 D5:1 F5:1  G5:.5 A5:.5 A#5:.5 C6:.5 D6:.5 C6:.5 A#5:.5 G5:.5  C6:3 r:1  F5:.5 A5:.5 C6:1 A5:.5 C6:.5 F6:1  E6:.5 C6:.5 A5:1 C6:1 r:1  D6:.5 C6:.5 A#5:.5 A5:.5 A#5:.5 C6:.5 D6:1  C6:.5 A5:.5 F#5:1 A5:1 r:1  A#5:.5 A5:.5 G5:.5 A#5:.5 D6:1 C6:.5 A#5:.5  A5:.5 G5:.5 E5:.5 G5:.5 C6:1 E6:1  F6:2 C6:1 A5:1  F5:3 r:1'):
        m.add(glock(x+12 if x<82 else x,1.2,.34),b*q,.2,1.1); m.add(clar(x-12,d*q*.6,.55),b*q,-.15,.9)
    return m
ALL=dict(yard=(yard,-23.5),garden=(garden,-24.5),seed=(seed,-25),flower=(flower,-23.5),robot=(robot,-24),belly=(belly,-27),finale=(finale,-22),dome=(dome,-23))
if __name__=='__main__':
    O=sys.argv[1]; os.makedirs(O,exist_ok=True); only=sys.argv[2].split(',') if len(sys.argv)>2 else ALL; J_=json.load(open(O+'/music_len.json')) if os.path.exists(O+'/music_len.json') else {}
    for k in only:
        f,r=ALL[k]; m=f(); y=m.out(r); sf.write(f'{O}/{k}.wav',y.T.astype('f4'),SR,subtype='PCM_16'); J_[k]=round(m.len,5); print(k,round(m.len,1),'秒 峰值',round(float(np.abs(y).max()),2),flush=True)
    json.dump(J_,open(O+'/music_len.json','w'))
