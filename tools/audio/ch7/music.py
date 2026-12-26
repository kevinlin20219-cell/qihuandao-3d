"""第七章的曲子（Claude 作曲，2026-12-27）。主题「大树的歌」：C 大调，从孩子弹的那四下石琴（月、叶、星、月 = C G E C）长出来。
前面是零零碎碎的几个音（树飘走了），八个人一件件做成事，乐器一样样加进来；片尾把第一到六章的主题各唱两小节，再合成一首。
全部用算式合成，没有采样、没有现成的歌。全章都在 C 大调和 A 小调里，孩子弹石琴（G C E）不会打架。
用法：python3 music.py 输出目录 [只做哪几首]。乐器底子用 ../ch3/synth.py。"""
import sys, json, os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../ch3'))
from synth import *
import soundfile as sf
N={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
nt=lambda s:N[s[:-1]]+12*(int(s[-1])+1)
def seq(txt):
    t=0;o=[]
    for w in txt.split():
        if w=='|': continue
        a,b=w.split(':'); b=float(b)
        if a!='r': o.append((nt(a),t,b))
        t+=b
    return o,t
# ---------- 乐器 ----------
def stone(m,d=2.4,v=1.):
    """石琴：和游戏里孩子敲的那三块一个声音"""
    f=hz(m); t=T(d); return fade((np.sin(2*np.pi*f*t)*np.exp(-t*2.6)+.24*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*8)+.09*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*20))*v*.27,.0015,.1)
def hum(m,d,v=1.,n=4,at=.5,rl=.9,cut=1500):
    """闭着嘴哼：几个人各差一点点"""
    f=hz(m); t=T(d+rl); e=np.minimum(1,t/at)**1.2*np.where(t>d,np.clip(1-(t-d)/rl,0,1)**1.5,1); y=np.zeros(len(t))
    for k in range(n): vb=.0040*np.clip((t-.4)/.6,0,1)*np.sin(2*np.pi*(4.7+R.uniform(0,.9))*t+R.uniform(0,6)); p=2*np.pi*np.cumsum(f*2**(R.normal(0,7)/1200)*(1+vb))/SR+R.uniform(0,6); y+=np.sin(p)+.45*np.sin(2*p+.3)+.16*np.sin(3*p)+.07*np.sin(4*p)
    return fade((lp(y/n,cut)*.24+bp(R.normal(size=len(t)),500,1800)*.006)*e*v,.02,.08)
def frame(v=1.,f=92,d=.62): t=T(d); return fade((np.sin(2*np.pi*(f*t+f*.55*(1-np.exp(-t*30))/30))*np.exp(-t*8.5)*.60+np.sin(2*np.pi*f*1.62*t)*np.exp(-t*15)*.16+bp(R.normal(size=len(t)),300,2400)*np.exp(-t*60)*.42)*v,.0012,.06)
def horn(m,d,v=1.):
    f=hz(m); t=T(d+.5); e=np.minimum(1,t/.30)**1.3*np.where(t>d,np.exp(-(t-d)*6),1); ph=2*np.pi*np.cumsum(f*(1+.0025*np.sin(2*np.pi*4.2*t)-.010*np.exp(-t*7)))/SR; b=e**1.6; x=np.sin(ph)+b*(.55*np.sin(2*ph)+.32*np.sin(3*ph)+.16*np.sin(4*ph)+.08*np.sin(5*ph)); return fade(lp(x,1500)*e*v*.17,.02,.1)
def glass(m,d=3.2,v=1.): f=hz(m); t=T(d); e=np.minimum(1,t/.018); return fade((np.sin(2*np.pi*f*t)+.18*np.sin(2*np.pi*f*2.32*t)*np.exp(-t*4)+.35*np.sin(2*np.pi*f*1.0025*t))*np.exp(-t*1.55)*e*v*.17,.003,.15)
def cello(m,d,v=1.):
    """大提琴独奏：近一点、暖一点"""
    f=hz(m); t=T(d+.2); e=np.minimum(1,t/.10)**.9*np.where(t>d-.04,np.exp(-(t-d+.04)*11),1)*(.88+.12*np.exp(-t*2)); vb=np.clip((t-.3)/.5,0,1)*.0050*np.sin(2*np.pi*5.1*t+R.uniform(0,6)); ph=2*np.pi*np.cumsum(f*(1+vb-.008*np.exp(-t*30)))/SR; x=sum(np.sin(h*ph+h*.6)/h**1.15 for h in range(1,int(min(18,7000/f))+1)); y=.45*x+.6*bp(x,170,420,1)+.35*bp(x,600,1300,1); return fade(lp(y,3600)*e*v*.085,.006,.06)
# ---------- 和弦、主题 ----------
CH={'C':'C3 G3 C4 E4','C/E':'E3 G3 C4 E4','C/G':'G2 G3 C4 E4','Cadd':'C3 G3 D4 E4','Am':'A2 E3 A3 C4','Am7':'A2 E3 G3 C4','F':'F2 C3 A3 C4','Fmaj':'F2 C3 A3 E4','Fadd':'F2 C3 G3 A3','G':'G2 D3 B3 D4','G/B':'B2 G3 B3 D4','G7':'G2 F3 B3 D4','Gsus':'G2 D3 G3 C4','Dm':'D3 A3 D4 F4','Dm7':'D3 A3 C4 F4','Em':'E3 B3 E4 G4','Em7':'E3 G3 B3 D4','E':'E3 B3 E4 G#4'}
ch=lambda n:[nt(x) for x in CH[n].split()]; Pn=lambda i,a=.5:a*np.sin(i*2.39); J=lambda s=.006:R.normal(0,s)
TA='C5:1 G4:1 E5:1.5 D5:.5 | C5:4 | D5:1 E5:1 G5:1.5 E5:.5 | D5:4 | C5:1 G4:1 E5:1.5 G5:.5 | A5:2 G5:1 E5:1 | F5:1 E5:1 D5:1 B4:1 | C5:4'; HA='C Am Em7 G C Fmaj G7 C'.split()
TB='A5:1.5 G5:.5 E5:1 G5:1 | F5:1.5 E5:.5 C5:2 | D5:1 F5:1 A5:1 F5:1 | E5:1 D5:1 G4:2 | A5:1.5 G5:.5 E5:1 C6:1 | B5:1 G5:1 E5:2 | F5:1 A5:1 G5:1 D5:1 | C5:4'; HB='Am F Dm C/G Am Em G7 C'.split()
def mel(m,txt,b0,q,f,beats=4):
    for x,b,d in seq(txt)[0]: f(x,(b0*beats+b)*q,d*q)
def mk(n,q,beats=4,wet=.34,room=2.8): m=Mix(n*beats*q,wet,room); m.len=n*beats*q; return m
def pad(m,n,t,d,v=.45,cut=1500,at=1.,up=12): [m.add(strings(x+up,d,v,at,1.2,cut),t,Pn(x),1.2) for x in n[1:]]
# ---------- 曲子 ----------
def trail():
    """雾里的小路：主题只剩几颗音，隔很远才掉下来一颗；佑佑的灯是玻璃琴。留很多空，听得见风"""
    q=60/66; bars='Am7 Fadd C/E Gsus Am7 Fadd Dm7 E Am7 Em7 Fmaj C/E Dm7 Am7 Fadd G'.split(); m=mk(len(bars),q,wet=.50,room=4.)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); m.add(bass(n[0],3.5*q,.26),t); pad(m,n,t,4*q,.30,1100,1.8)
        for k,p in enumerate((1,2,3) if i%2==0 else (3,2)): m.add(harp(n[p]+12,3.,.24),t+(k*1.+.5)*q+J(.01),-.4+.35*k,1.5)
        if i%4==3: m.add(glass(n[2]+24,3.6,.26),t+2.5*q,.6,1.8)
    for x,b,d in seq('r:4 | C5:1 G4:1 E5:2 | r:4 | r:4 | r:4 | A4:1 E4:1 C5:2 | r:2 A4:1 F4:1 | G#4:4 | C5:1 G4:1 E5:2 | D5:4 | r:4 | C5:1 G4:1 E5:1.5 D5:.5 | C5:3 A4:1 | A4:4 | r:4 | B4:2 D5:2')[0]: m.add(celesta(x+12,3.,.62),b*q,.1,1.5); m.add(hum(x,d*q*.95,.30,3,.25,.6),b*q,-.15,1.6)
    return m
def lull():
    """雾之心在睡觉：摇篮一样的三拍，一高一低跟着它呼气吸气"""
    q=60/84; bars='C Fmaj C/E G Am7 Fmaj Dm7 G C Em7 Fmaj C/E Dm7 G7 C C'.split(); m=mk(len(bars)*2,q,3,wet=.44,room=3.4)
    for r in(0,1):
        for i,c in enumerate(bars):
            t=(i+16*r)*3*q; n=ch(c); m.add(bass(n[0],2.6*q,.34),t); [m.add(harp(n[p]+12*(p>1),2.4,.30 if k==0 else .20),t+k*q+J(),-.35+.25*k,1.3) for k,p in enumerate((1,2,3))]; [m.add(strings(x+12,3*q,.26+.14*r,1.0,1.1,1200),t,Pn(x),1.3) for x in n[1:]]
            if r: [m.add(hum(x+12,3*q,.24,3,.5,.8),t,Pn(x,.5),1.4) for x in n[2:]]
    K='C5:2 G4:1 | E5:3 | G5:2 E5:1 | D5:3 | C5:2 E5:1 | A5:2 G5:1 | F5:2 E5:1 | D5:3 | C5:2 G4:1 | E5:2 G5:1 | A5:3 | G5:2 E5:1 | F5:2 A5:1 | G5:2 D5:1 | C5:3 | C5:3'
    mel(m,K,0,q,lambda x,t,d:m.add(celesta(x+12,2.6,.70),t,.08,1.3),3); mel(m,K,16,q,lambda x,t,d:(m.add(clar(x-12,d*.95,.60),t,-.12,1.2),m.add(celesta(x+12,2.4,.24),t,.3,1.4)),3); return m
def garden():
    """小温室、樱花：拨奏和竖琴，轻轻快快，长笛唱大树的歌"""
    q=60/104; bars=HA+HB+HA+HB; m=mk(len(bars),q,wet=.28,room=2.3)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); L=i//8
        for k,(p,v) in enumerate(((0,.80),(2,.38),(1,.52),(3,.36))): m.add(pizz(n[p]+(12 if p>1 else 0),.45,v),t+k*q+J(.004),-.25+.14*k)
        for k,p in enumerate((1,2,3,2,1,2,3,2)): m.add(harp(n[p]+12,1.7,.13+.03*(L>1)),t+k*.5*q+J(),.45-.1*k,1.2)
        m.add(shaker(.30,.06),t+q,.5,.5); m.add(shaker(.36,.06),t+3*q,.5,.5)
        if L>=1: pad(m,n,t,4*q,.26+.06*L,1300,.8)
        if i%4==3: m.add(glock(n[3]+24,2.2,.16),t+3*q,.5,1.4)
    mel(m,TA,0,q,lambda x,t,d:m.add(stone(x,2.,.72),t,.05,1.1)); mel(m,TB,8,q,lambda x,t,d:m.add(flute(x,d*.92,.62),t,-.12,1.2)); mel(m,TA,16,q,lambda x,t,d:(m.add(flute(x,d*.92,.58),t,-.12,1.2),m.add(stone(x-12,1.8,.30),t,.2,1.1))); mel(m,TB,24,q,lambda x,t,d:(m.add(clar(x-12,d*.92,.56),t,.12,1.1),m.add(celesta(x+12,1.8,.24),t,-.3,1.3)))
    return m
def craft():
    """雪地水车、齿轮小门：一步一步往前推。低音拨奏像轮子转，单簧管和木块一问一答"""
    q=60/96; A='Am Am F G Am Em F G'.split(); bars=A+HA+A+HA; m=mk(len(bars),q,wet=.24,room=2.)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); L=i//8
        for k,(p,v) in enumerate(((0,.92),(1,.40),(0,.50),(2,.45),(0,.80),(1,.40),(3,.45),(2,.40))): m.add(pizz(n[p]+(12 if p>1 else 0),.36,v*.85),t+k*.5*q+J(.003),-.28+.08*k,.9)
        m.add(frame(.38),t,0,.8); m.add(frame(.24,112),t+2*q,.08,.8); m.add(block(.24,760),t+1.5*q,-.5,.8); m.add(block(.16,1000),t+3.5*q,.5,.8)
        if L in(1,3): pad(m,n,t,4*q,.34,1400,.8)
    K='A4:.5 r:.5 C5:.5 r:.5 E5:1 C5:1 | A4:2 r:2 | F4:.5 A4:.5 C5:1 A4:1 C5:1 | B4:1 D5:1 r:2 | E5:.5 r:.5 C5:.5 r:.5 A4:1 C5:1 | B4:1 G4:1 E4:2 | A4:1 C5:.5 D5:.5 F5:1 E5:1 | D5:2 B4:1 r:1'
    mel(m,K,0,q,lambda x,t,d:m.add(clar(x,d*.86,.70),t,.10,1.)); mel(m,TA,8,q,lambda x,t,d:(m.add(cello(x-12,d*.96,.95),t,-.15,1.1),m.add(harp(x+12,1.6,.20),t,.3,1.2))); mel(m,K,16,q,lambda x,t,d:(m.add(clar(x,d*.86,.55),t,.10,1.),m.add(flute(x+12,d*.86,.28),t,-.2,1.1))); mel(m,TA,24,q,lambda x,t,d:(m.add(horn(x-12,d*.95,.62),t,-.1,1.2),m.add(stone(x,1.8,.40),t,.2,1.1)))
    return m
def fog():
    """雾醒了：拨奏小跑，弦乐一涨一落像大口喘气。着急，但不吓人"""
    q=60/118; bars='Am Am F G Am Am Dm7 E Am C/E F G Dm7 Am F E'.split(); m=mk(len(bars),q,wet=.30,room=2.6)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c)
        for k in range(8): m.add(pizz(n[(0,2,1,2,0,3,1,2)[k]]+(12 if k%2 else 0),.30,(.80 if k%4==0 else .42)),t+k*.5*q+J(.003),-.3+.08*k,.9)
        m.add(frame(.44),t,0,.8); m.add(frame(.26,110),t+2.5*q,.1,.8); m.add(frame(.32,98),t+3*q,.05,.8); [m.add(shaker(.34 if k%2 else .16,.05),t+k*.5*q,.5,.4) for k in range(8)]
        up=i%2==0; [m.add(strings(x+12,(3.2 if up else 2.2)*q,.62 if up else .36,1.7 if up else .3,.9,1900 if up else 1200),t,Pn(x),1.1) for x in n[1:]]
    mel(m,'A4:1.5 C5:.5 E5:1 C5:1 | B4:1 A4:3 | F4:1 A4:1 C5:1.5 A4:.5 | G4:1 B4:1 D5:2 | A4:1.5 C5:.5 E5:1 G5:1 | F5:1 E5:3 | D5:1 F5:1 A5:1 F5:1 | E5:1 G#4:1 B4:2 | C5:1 G4:1 E5:1.5 D5:.5 | C5:4 | A4:1 C5:1 F5:1.5 E5:.5 | D5:4 | F5:1.5 E5:.5 D5:1 C5:1 | E5:1 C5:1 A4:2 | A4:1 C5:1 F5:2 | E5:2 B4:2',0,q,lambda x,t,d:(m.add(cello(x-12,d*.94,.90),t,-.12,1.1),m.add(clar(x,d*.88,.32),t,.2,1.1))); return m
def seed():
    """种幼苗：很近的大提琴，竖琴像水滴；第二遍大家轻轻哼起来"""
    q=60/72; bars=HA+HB+HA; m=mk(len(bars),q,wet=.40,room=3.2)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); L=i//8; m.add(bass(n[0],3.4*q,.34),t); pad(m,n,t,4*q,.30+.08*L,1300,1.2)
        for k,p in enumerate((1,2,3,2)): m.add(harp(n[p]+12,2.6,.26),t+k*q+(.5*q if L else 0)+J(),-.35+.22*k,1.3)
        if L==2: [m.add(hum(x+12,4*q,.30,4,.6,.9),t,Pn(x,.6),1.3) for x in n[1:]]
        if i%4==1: m.add(glass(n[3]+24,3.4,.22),t+2*q,.55,1.7)
    mel(m,TA,0,q,lambda x,t,d:m.add(cello(x-12,d*.97,1.05),t,-.05,1.2)); mel(m,TB,8,q,lambda x,t,d:(m.add(flute(x,d*.94,.52),t,.14,1.3),m.add(cello(x-24 if x>76 else x-12,d*.97,.46),t,-.2,1.2))); mel(m,TA,16,q,lambda x,t,d:(m.add(cello(x-12,d*.97,.90),t,-.05,1.2),m.add(celesta(x+12,2.6,.36),t,.25,1.4),m.add(hum(x,d*.95,.34,3,.18,.4),t,.1,1.3))); return m
def pull():
    """八个人一起拉：一步一沉的鼓，乐器一样样加进来，把主题越抬越高。低音留得少，喊口令听得清"""
    q=60/88; bars=['C']*2+['Am']*2+HA+HB+HA; m=mk(len(bars),q,wet=.30,room=2.6)
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); L=0 if i<4 else 1+(i-4)//8
        m.add(frame(.52,80,.8),t,0,.9); m.add(frame(.30,96),t+2*q,.05,.8); (L>0) and m.add(frame(.24,104),t+3*q,.1,.8); m.add(bass(n[0],3.2*q,.36),t)
        for k in range(8): m.add(pizz(n[(0,1,2,1,0,1,3,2)[k]]+12,.36,.40 if k%2==0 else .26),t+k*.5*q+J(.003),-.3+.08*k,.9)
        pad(m,n,t,4*q,(.22,.34,.48,.62)[L],1300+300*L,.8)
        if L==3: [m.add(hum(x+12,4*q,.30,4,.5,.8,1700),t,Pn(x,.6),1.2) for x in n[1:]]; [m.add(shaker(.30 if k%2 else .14,.05),t+k*.5*q,.5,.4) for k in range(8)]
    mel(m,TA,4,q,lambda x,t,d:m.add(horn(x-12,d*.95,.80),t,-.1,1.2)); mel(m,TB,12,q,lambda x,t,d:(m.add(horn(x-12,d*.95,.60),t,-.1,1.2),m.add(strings(x,d*.97,1.0,.2,.6,2800),t,.15,1.1))); mel(m,TA,20,q,lambda x,t,d:(m.add(strings(x,d*.97,1.4,.18,.6,3400),t,.12,1.1),m.add(horn(x-12,d*.95,.66),t,-.12,1.2),m.add(glock(x+12,2.2,.22),t,.4,1.3))); return m
def finale():
    """天亮了：大树的歌 → 第一到六章的主题各唱两小节 → 全体一起唱 → 石琴再敲那四下"""
    q=60/84; tr=lambda s,k:' '.join(w if w[0] in 'r|' else (lambda a,b:'C C# D D# E F F# G G# A A# B'.split()[(nt(a)+k)%12]+str((nt(a)+k)//12-1)+':'+b)(*w.split(':')) for w in s.split())
    Q=[('G4:1 C5:1 E5:1.5 D5:.5 | D5:1 B4:.5 C5:.5 D5:2',0,'C G','flute'),('E5:.5 C#5:.5 E5:.5 A5:1.5 G#5:.5 F#5:.5 | E5:1.5 B4:.5 E5:2',-9,'C G','clar'),('A4:1 D5:1 F#5:2 | E5:2 D5:2',-2,'C Cadd','box'),('A4:1 C5:1 F5:1.5 E5:.5 | D5:1 C5:1 A4:2',7,'C Am','wood'),('D5:1 E5:1 G5:2 | E5:1 D5:1 B4:2',5,'C Am','flute'),('D5:1 A5:1.5 G5:.5 F#5:1 | E5:1 F#5:.5 E5:.5 C#5:2',-2,'C Em','cello')]
    bars=HA+' '.join(c for *_,c,_ in Q).split()+HB+HA+HB+['F','G','C','C']; m=mk(len(bars),q,wet=.40,room=3.4); S0,S1,S2,S3,S4=8,20,28,36,44
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); L=0 if i<S0 else 1 if i<S1 else 2 if i<S2 else 3 if i<S4 else 0; end=i>=S4; m.add(bass(n[0],3.4*q,.44),t); pad(m,n,t,4*q,(.36,.36,.60,.74)[L],1500+420*L,.9)
        A=n[1:]+[x+12 for x in n[1:]]; 
        for k,p in enumerate((0,1,2,3,4,5,4,3) if L!=1 else (0,2,1,2,0,2,1,2)): m.add(harp(A[p]+(12 if L>=3 and k==0 else 0),2.,(.22 if k%4==0 else .15)),t+k*.5*q+J(),-.45+.12*k,1.2)
        if L>=2: m.add(frame(.42,80,.9),t,0,1.); m.add(frame(.26,100),t+2*q,.1,1.); [m.add(shaker(.26 if k%2 else .12,.05),t+k*.5*q,.5,.5) for k in range(8)]
        if L==3: m.add(timp(36 if n[0]%12==0 else 43,1.8,.34),t,0,1.); [m.add(hum(x+12,4*q,.38,4,.5,.9,1800),t,Pn(x,.6),1.3) for x in n[1:]]
        if i in(7,19,27,35): m.add(swell(3*q,.9),t+q,0,.9)
    mel(m,TA,0,q,lambda x,t,d:(m.add(celesta(x+12,3.,.60),t,.1,1.3),m.add(cello(x-12,d*.97,.62),t,-.15,1.2)))
    V=dict(flute=lambda x,t,d:m.add(flute(x,d*.93,.74),t,-.15,1.2),clar=lambda x,t,d:m.add(clar(x,d*.92,.70),t,.15,1.1),box=lambda x,t,d:m.add(celesta(x+12,2.8,.72),t,-.1,1.3),wood=lambda x,t,d:(m.add(stone(x,1.8,.66),t,.1,1.1),m.add(pizz(x-12,.5,.4),t,.2,1.)),cello=lambda x,t,d:m.add(cello(x-12 if x>70 else x,d*.96,1.05),t,-.1,1.2))
    for k,(s,up,_,who) in enumerate(Q): mel(m,tr(s,up),S0+2*k,q,V[who])
    big=lambda g:(lambda x,t,d:(m.add(strings(x,d*.98,1.5*g,.18,.8,3400),t,-.15,1.1),m.add(horn(x-12,d*.95,.60*g),t,.12,1.2),m.add(flute(x+12 if x<79 else x,d*.93,.30*g),t,-.3,1.3),m.add(glock(x+12,2.2,.18*g),t,.4,1.4)))
    mel(m,TB,S1,q,big(.72)); mel(m,TA,S2,q,big(1.)); mel(m,TB,S3,q,big(1.06)); mel(m,'A5:2 G5:1 F5:1 | D5:2 G5:2 | r:4 | r:4',S4,q,big(.7))
    for k,x in enumerate(('C5','G4','E5','C5')): m.add(stone(nt(x),3.4,.80),((S4+2)*4+k)*q,-.1+.1*k,1.4)
    return m
ALL=dict(trail=(trail,-27),lull=(lull,-26),garden=(garden,-25),craft=(craft,-24.5),fog=(fog,-23.5),seed=(seed,-25.5),pull=(pull,-24),finale=(finale,-22))
if __name__=='__main__':
    O=sys.argv[1]; os.makedirs(O,exist_ok=True); only=sys.argv[2].split(',') if len(sys.argv)>2 else ALL; J_=json.load(open(O+'/music_len.json')) if os.path.exists(O+'/music_len.json') else {}
    for k in only:
        f,r=ALL[k]; m=f(); y=m.out(r); sf.write(f'{O}/{k}.wav',y.T.astype('f4'),SR,subtype='PCM_16'); J_[k]=round(m.len,5); print(k,round(m.len,1),'秒 峰值',round(float(np.abs(y).max()),2),flush=True)
    json.dump(J_,open(O+'/music_len.json','w'))
