"""第二章六首曲子（Claude 作曲，2026-12-26；分段是用户 12-26 18:02 同意的）。用法：python3 music.py 输出目录 [只做哪几首]
两个主题：2D 版的老旋律《河岸水纹》（O2，高半个音，降 E 大调）和新主题「跟着水走」（A 大调，M2）。
  trail 跟着水痕找人 = O2 钢琴；rescue 分两队救人 = M2 隔着河一问一答；craft 找材料做木筏 = M2 轻快；
  rapids 漂急流 = M2 加快加鼓；turtle 帮石龟 = M2 慢下来，大提琴；finale 过关 = 两件乐器走到一起，全体进来。"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ch1'))
from inst import *
CH={k:[nt(x) for x in v.split()] for k,v in {'A':'A2 E3 A3 C#4','E/G#':'G#2 E3 B3 E4','F#m':'F#2 C#3 A3 C#4','D':'D3 A3 D4 F#4','A/C#':'C#3 A3 C#4 E4','Bm7':'B2 F#3 A3 D4','E7s':'E2 B2 D3 A3','E7':'E2 B2 D3 G#3','C#m':'C#3 G#3 C#4 E4','E':'E2 B2 G#3 B3','F#m7':'F#2 C#3 E3 A3','DM7':'D3 A3 C#4 F#4',
 'Eb':'Eb3 Bb3 Eb4 G4','Cm':'C3 G3 C4 Eb4','Ab':'Ab2 Eb3 Ab3 C4','Bb':'Bb2 F3 Bb3 D4','Bbs':'Bb2 F3 Bb3 Eb4','Fm':'F2 C3 F3 Ab3','Gm':'G2 D3 G3 Bb3'}.items()}
M2='E5:.5 C#5:.5 E5:.5 A5:1.5 G#5:.5 F#5:.5 | E5:1.5 B4:.5 E5:2 | F#5:.5 E5:.5 C#5:.5 A4:1.5 C#5:.5 E5:.5 | F#5:3 r:1 | E5:.5 C#5:.5 E5:.5 A5:1.5 B5:.5 C#6:.5 | B5:1 A5:.5 F#5:1.5 D5:1 | E5:.5 F#5:.5 A5:1 B5:1 A5:.5 F#5:.5 | G#5:2 E5:1 r:1'
M2b='E5:.5 C#5:.5 E5:.5 A5:1.5 G#5:.5 F#5:.5 | E5:1.5 B4:.5 E5:2 | F#5:.5 E5:.5 C#5:.5 A4:1.5 C#5:.5 F#5:.5 | G#5:1.5 E5:.5 C#5:2 | D5:.5 F#5:.5 A5:1 D6:1 C#6:.5 B5:.5 | C#6:1 A5:1 B5:.5 A5:.5 F#5:1 | E5:.5 G#5:.5 B5:1 A5:.5 G#5:.5 F#5:.5 G#5:.5 | A5:3 r:1'
HM='A E/G# F#m D A/C# Bm7 E7s E7'.split(); HMb=['A','E/G#','F#m','C#m','D','A/C# Bm7','E7','A']
O2='D5:1 B4:2 A4:1 F#4:2 | B4:1 A4:2 F#4:1 D4:2 | G4:1 B4:2 D5:1 B4:2 | A4:1 F#4:2 E4:1 A4:2 | E4:1 G4:2 B4:1 D5:2 | F#4:1 A4:2 C#5:1 A4:2 | B4:1 D5:2 B4:1 G4:2 | A4:1 F#4:2 E4:1 D4:2'
run=lambda m,n,t,q,w,v,pan=.32:[m.add(marimba(n[p]+12+(12 if n[p]<46 else 0),.8,(v if k%4==0 else v*.6),.55),t+k*.5*q+J(.004),pan-.05*(k%4),1.) for k,p in enumerate((0,2,3,2,1,3,2,3)[:int(w*2)])]
def trail():
    """跟着水痕找人：钢琴一圈一圈往前流，偶尔两滴水；第二遍弦乐和长笛；中间一段长笛抬头看河对面"""
    e=60/160; tr=1; H='Eb Cm Ab Bb Fm Gm Ab Bbs'.split(); bs=['Eb']+H+H+'Cm Ab Eb Bb Cm Fm Ab Bb'.split(); m=mk(len(bs)*6,e,.38,3.)
    def f(i,c,t,w,h):
        n=CH[c]; L=0 if i<9 else 1 if i<17 else 2
        for k,p in enumerate((0,1,2,3,2,1)): m.add(piano(n[p]+(12 if k and n[p]<54 else 0),2.2*e,(.46 if k==0 else .28)+.03*min(L,1)),t+k*e+J(.006),-.25+.06*k,1.1)
        m.add(bass(low(n[0]),5*e,.26+.08*min(L,1)),t)
        if i%4==2: m.add(celesta(n[3]+24,2.2,.12),t+2*e,.55,1.9); m.add(celesta(n[2]+24,2.2,.09),t+5*e,-.5,1.9)
        if L: pad(m,[x+(12 if x<60 else 0) for x in n[1:]],t,6*e,.46,1600,.8)
    bars(m,bs,e,6,f)
    line(m,O2,6,e,lambda x,t,d,v:(m.add(piano(x+tr+12,d+.35,.80*v,False),t,.1,1.2),m.add(piano(x+tr,d+.2,.34*v),t+.008,.05,1.1)),phrase=12)
    line(m,O2,54,e,lambda x,t,d,v:(m.add(piano(x+tr+12,min(3,d+.35),.66*v,False),t,.12,1.2),m.add(flute(x+tr+12,d*.95,.34*v),t+.01,-.2,1.4),m.add(strings(x+tr,d*.98,.95*v,.2,.7,2300),t,-.3,1.1)),phrase=12)
    line(m,'G5:2 F5:1 Eb5:3 | C5:2 Eb5:1 Ab5:3 | G5:2 Bb5:1 G5:3 | F5:6 | G5:2 F5:1 Eb5:2 C5:1 | Ab5:2 G5:1 F5:3 | Eb5:2 F5:1 G5:2 Ab5:1 | F5:6',102,e,lambda x,t,d,v:(m.add(flute(x,d*.96,.66*v),t,-.15,1.3),m.add(piano(x+12,min(2.4,d+.3),.28*v,False),t+.01,.3,1.4)),phrase=24)
    return m
def rescue():
    """分两队救人：左岸单簧管问一句，右岸长笛隔着水答一句；问答越来越近，最后四小节两件乐器一起唱"""
    q=60/76; bs=['F#m7','DM7','A/C#','E','F#m7','Bm7','D','E7s E7']+['F#m7','C#m','DM7','A/C#','Bm7','F#m7','E7s','E7']+['A','F#m7','D E7','A']; m=mk(len(bs)*4,q,.42,3.2)
    def f(i,c,t,w,h):
        n=CH[c]; L=0 if i<8 else 1 if i<16 else 2
        for k,p in enumerate((0,1,2,3,2,1,2,3)[:int(w*2)]): m.add(piano(n[p]+(12 if p and n[p]<57 else 0),1.6*q,(.50 if k==0 else .34)+.04*L),t+k*.5*q+J(.007),-.18+.05*k,1.1)
        pad(m,[x+12 for x in n[1:]],t,w*q,.36+.10*L,1250+250*L,1.2); m.add(bass(low(n[0]),w*q*.85,.26),t)
        if L==1:
            for k in range(4): m.add(pizz(low(n[0]) if k%2==0 else n[1],.45,.46),t+k*q,.1); m.add(shaker(.20,.07),t+(k+.5)*q,.45,.6)
    bars(m,bs,q,4,f)
    C='E4:.5 C#4:.5 E4:1 A4:2 | r:4 | A4:1 G#4:.5 F#4:.5 E4:2 | r:4 | E4:.5 C#4:.5 E4:1 A4:1 C#5:1 | r:4 | F#4:1 A4:1 D5:1 C#5:.5 B4:.5 | A4:2 G#4:2 | A4:1.5 G#4:.5 F#4:2 | r:4 | F#4:1 A4:1 C#5:2 | r:4 | D5:1.5 C#5:.5 B4:2 | r:4 | A4:2 F#4:2 | G#4:4 | C#5:.5 A4:.5 C#5:1 E5:2 | E5:1 C#5:1 A4:2 | D5:2 B4:2 | C#5:4'
    F='r:4 | r:1 E5:.5 C#5:.5 E5:.5 A5:1.5 | r:4 | r:1 F#5:.5 E5:.5 B4:2 | r:4 | D5:1 F#5:1 A5:1.5 F#5:.5 | r:4 | r:.5 B5:.5 A5:1 G#5:2 | r:4 | r:1 E5:1 G#5:2 | r:4 | r:1 E5:1 A5:2 | r:4 | r:1 C#5:1 F#5:1 A5:1 | B5:2 A5:2 | G#5:2 B5:2 | E5:.5 C#5:.5 E5:1 A5:2 | G#5:1 F#5:1 E5:2 | F#5:1 A5:1 B5:1 G#5:1 | A5:4'
    far=lambda t:t<63.5*q; line(m,C,0,q,lambda x,t,d,v:m.add(clar(x,d*.96,.92*v),t,-.5 if far(t) else -.2,1.)); line(m,F,0,q,lambda x,t,d,v:m.add(flute(x,d*.96,(.50 if far(t) else .56)*v),t,.5 if far(t) else .2,1.9 if far(t) else 1.3))
    return m
def craft():
    """找材料、做木筏：木琴像溪水往前跑，吉他扫弦，长笛带路；中间一段像在敲敲打打，木鱼就是小锤子"""
    q=60/112; bs=['A','A']+HM+'D A/C# Bm7 E F#m D Bm7 E7'.split()+HMb; m=mk(len(bs)*4,q,.26,2.2)
    def f(i,c,t,w,h):
        n=CH[c]; L=0 if i<2 else 1 if i<10 else 2 if i<18 else 3; run(m,n,t,q,w,.50 if L!=2 else .34)
        if L:
            m.add(dbass(low(n[0]),.8,.72),t); m.add(dbass(n[1]-(12 if n[1]>52 else 0),.6,.48),t+(1.5 if w==4 else 1)*q)
            if w==4: m.add(dbass(low(n[0]),.6,.52),t+2.5*q)
            for b in np.arange(w)[1::2]: strum(m,n,t+b*q,.32,.42,-.38)
            pad(m,[x+12 for x in n[1:]],t,w*q,.24+.06*L,1500+200*L,.5)
        if h:
            for k in range(8): m.add(shaker((.5 if k%2 else .2)*(.5+.17*L),.065),t+k*.5*q,.5,.4)
            if L in(1,3): m.add(block(.26,900),t+2.5*q,-.55,.7)
            if L==2: m.add(block(.62,980),t+3*q,-.5,.8); m.add(block(.48,980),t+3.5*q,-.5,.8); m.add(block(.40,740),t+1.5*q,.5,.8)
            if i in(9,17,25): m.add(glock(n[3]+24,2.2,.18),t+2*q,.6,1.6)
    bars(m,bs,q,4,f)
    line(m,M2,8,q,lambda x,t,d,v:m.add(flute(x,d*.86,.84*v),t,-.1,1.1))
    line(m,'A4:.5 D5:.5 F#5:1 E5:.5 D5:.5 r:1 | A4:.5 C#5:.5 E5:1 D5:.5 C#5:.5 r:1 | B4:.5 D5:.5 F#5:1 A5:1 F#5:1 | G#5:2 E5:1 r:1 | C#5:.5 F#5:.5 A5:1 G#5:.5 F#5:.5 r:1 | D5:.5 F#5:.5 A5:1 B5:.5 A5:.5 r:1 | F#5:1 D5:.5 F#5:.5 B5:1 A5:1 | G#5:1 B5:1 E5:1 r:1',40,q,lambda x,t,d,v:(m.add(clar(x,d*.76,1.05*v),t,.1,1.),m.add(marimba(x+12,.8,.44*v,.7),t,-.25,1.1)))
    line(m,M2b,72,q,lambda x,t,d,v:(m.add(flute(x,d*.86,.76*v),t,-.1,1.1),m.add(clar(x-12,d*.84,.54*v),t,.2,1.),m.add(marimba(x+12 if x<84 else x,.7,.20*v),t,.4,1.2)))
    return m
def rapids():
    """漂急流：同一段旋律跑起来，鼓点推着木筏走，弦乐来回划；刺激但不吓人"""
    q=60/138; bs='A A D D F#m F#m E E A C#m D Bm7 E7s E7 A A F#m D A/C# E'.split(); m=mk(len(bs)*4,q,.22,1.9)
    def f(i,c,t,w,h):
        n=CH[c]; L=0 if i<8 else 1; run(m,n,t,q,w,.46,.4)
        for k,(g,z) in enumerate(((.95,82),(0,0),(0,98),(.55,98),(.75,82),(0,0),(.55,110),(.45,122))):
            if g: m.add(tom(g,z),t+k*.5*q,-.15 if z<100 else .25,.7)
        for k in range(8): x=n[(1,2,3,2,1,2,3,2)[k]]+12; m.add(strings(x,.40*q,.80 if k%4==0 else .52,.03,.12,2100),t+k*.5*q+J(.003),-.35,.8)
        for k in range(16): m.add(shaker(.7 if k%4==2 else .28,.05),t+k*.25*q,.5,.3)
        m.add(dbass(low(n[0]),.6,.85),t); m.add(dbass(low(n[0]),.4,.55),t+1.5*q); m.add(dbass(n[1]-(12 if n[1]>52 else 0),.5,.70),t+2.5*q); pad(m,[x+12 for x in n[1:]],t,4*q,.34+.08*L,1900,.4)
        if i in(7,15,19): m.add(swell(3*q,1.4),t+q,0,.6)
        if i in(8,16): m.add(glock(n[3]+24,2.,.26),t,.4,1.3)
    bars(m,bs,q,4,f)
    line(m,'E5:.5 C#5:.5 E5:.5 A5:2.5 | B5:1 A5:1 E5:2 | F#5:.5 D5:.5 F#5:.5 A5:2.5 | B5:1 A5:1 F#5:2 | F#5:.5 C#5:.5 F#5:.5 A5:2.5 | B5:.5 A5:.5 G#5:1 F#5:2 | E5:.5 G#5:.5 B5:1.5 A5:.5 G#5:1 | E5:3 r:1',0,q,lambda x,t,d,v:(m.add(horn(x-12,d*.88,1.05*v),t,.15,1.),m.add(flute(x,d*.86,.66*v),t,-.1,1.)))
    line(m,'E5:.5 C#5:.5 E5:.5 A5:1.5 G#5:.5 F#5:.5 | G#5:1.5 E5:.5 C#5:2 | D5:.5 F#5:.5 A5:1 D6:1 C#6:.5 B5:.5 | D6:1 B5:1 F#5:2 | E5:.5 F#5:.5 A5:1 B5:1 A5:1 | G#5:.5 B5:.5 D6:1 B5:1 G#5:1 | A5:4 | r:4 | C#6:1 A5:.5 F#5:.5 A5:2 | D6:1 A5:.5 F#5:.5 A5:2 | C#6:1 A5:.5 E5:.5 A5:2 | B5:1 G#5:1 E5:1 r:1',32,q,lambda x,t,d,v:(m.add(strings(x,d*.96,1.5*v,.05,.3,3400),t,-.2,.9),m.add(flute(x,d*.86,.74*v),t,.1,1.),m.add(horn(x-12,d*.88,.70*v),t,.2,1.)))
    return m
def turtle():
    """帮石龟：很慢，大提琴像石龟在哼，八音盒是滴下来的水；后半段长笛来帮忙"""
    q=60/72; bs='A DM7 A/C# E F#m7 Bm7 E7s E7 D A/C# Bm7 F#m7 D E A A'.split(); m=mk(len(bs)*4,q,.44,3.4)
    def f(i,c,t,w,h):
        n=CH[c]; L=i//8
        for k,p in enumerate((0,1,2,3)): m.add(piano(n[p]+(12 if p and n[p]<57 else 0),2.4*q,.44 if k==0 else .30),t+k*q*.5+J(.008),-.2+.08*k,1.2)
        m.add(piano(n[2]+12,2*q,.24),t+2.5*q,.15,1.3); m.add(bass(low(n[0]),3.4*q,.30),t); pad(m,[x+12 for x in n[1:]],t,4*q,.34+.12*L,1200+300*L,1.3)
        if i%2: m.add(celesta(n[3]+24,2.6,.20),t+3*q,.5,1.8); m.add(celesta(n[2]+24,2.6,.15),t+3.5*q,-.5,1.8)
    bars(m,bs,q,4,f)
    line(m,'E4:1 C#4:1 E4:2 | A4:3 F#4:1 | E4:1 C#4:1 A3:2 | B3:3 r:1 | C#4:1 E4:1 A4:2 | F#4:2 D4:2 | E4:2 A4:1 F#4:1 | G#4:3 r:1 | D4:2 F#4:2 | E4:2 C#4:2 | D4:2 F#4:2 | C#4:2 E4:2 | F#4:2 A4:2 | G#4:2 E4:2 | C#4:4 | A3:3 r:1',0,q,lambda x,t,d,v:m.add(cello(x,d*.95,(.95 if t<31*q else .62)*v,.14),t,-.15,1.2))
    line(m,'F#5:1.5 E5:.5 D5:2 | E5:1.5 C#5:.5 A4:2 | D5:1 F#5:1 A5:2 | G#5:1 F#5:1 E5:2 | F#5:1 A5:1 D6:1.5 C#6:.5 | B5:2 G#5:2 | A5:4 | r:4',32,q,lambda x,t,d,v:(m.add(flute(x,d*.96,.56*v),t,.2,1.4),m.add(celesta(x+12 if x<84 else x,2.6,.20*v),t+.01,.4,1.6)))
    return m
def finale():
    """过关：先是左右两件乐器并排唱，再是主题两遍，圆号、弦乐、钟琴、定音鼓都进来，最后四小节收住"""
    q=60/104; bs=['A','F#m7','D E7','A']+HM+HMb+['D','A/C#','Bm7 E7','A']; m=mk(len(bs)*4,q,.34,2.8)
    def f(i,c,t,w,h):
        n=CH[c]; L=0 if i<4 else 1 if i<12 else 2
        if L==0: [m.add(piano(n[p]+(12 if p and n[p]<57 else 0),1.4*q,.50 if k==0 else .36),t+k*.5*q+J(.006),-.2+.05*k,1.1) for k,p in enumerate((0,1,2,3,2,1,2,3)[:int(w*2)])]
        else:
            run(m,n,t,q,w,.42); [strum(m,n,t+b*q,.30,.42,-.38) for b in np.arange(w)[1::2]]; m.add(dbass(low(n[0]),.8,.74),t); m.add(dbass(n[1]-(12 if n[1]>52 else 0),.6,.5),t+w/2*q)
            if h:
                [m.add(shaker((.5 if k%2 else .2)*.8,.065),t+k*.5*q,.5,.4) for k in range(8)]; m.add(glock(n[3]+24,2.4,.14),t+2*q,.6,1.6)
                if i%2==0: m.add(timp(low(n[0]) if low(n[0])<50 else n[0]-12,2.,.34),t,0,.9)
        pad(m,[x+12 for x in n[1:]],t,w*q,.34+.15*L,1500+450*L,.7)
        if i in(3,11,19) and h: m.add(swell(2.5*q,1.1),t+1.5*q,0,.8)
    bars(m,bs,q,4,f)
    line(m,'C#5:.5 A4:.5 C#5:1 E5:2 | E5:1 C#5:1 A4:2 | D5:2 B4:2 | C#5:3 r:1',0,q,lambda x,t,d,v:m.add(clar(x,d*.95,.86*v),t,-.2,1.1)); line(m,'E5:.5 C#5:.5 E5:1 A5:2 | G#5:1 F#5:1 E5:2 | F#5:1 A5:1 B5:1 G#5:1 | A5:3 r:1',0,q,lambda x,t,d,v:m.add(flute(x,d*.95,.60*v),t,.2,1.2))
    line(m,M2,16,q,lambda x,t,d,v:(m.add(flute(x,d*.88,.72*v),t,-.1,1.1),m.add(clar(x-12,d*.88,.62*v),t,.2,1.),m.add(strings(x,d*.96,.75*v,.10,.5,2800),t,-.3,1.)))
    both=lambda x,t,d,v:(m.add(strings(x,d*.97,1.45*v,.08,.5,3300),t,-.25,1.),m.add(flute(x,d*.88,.66*v),t,.05,1.1),m.add(horn(x-12,d*.92,.90*v),t,.2,1.1),m.add(celesta(x+12 if x<84 else x,1.8,.20*v),t,.4,1.4))
    line(m,M2b,48,q,both); line(m,'F#5:1 A5:1 D6:1.5 C#6:.5 | C#6:1 A5:1 E5:2 | D5:.5 F#5:.5 A5:1 G#5:1 B5:1 | A5:4',80,q,both)
    return m
ALL=dict(trail=(trail,-23),rescue=(rescue,-24.2),craft=(craft,-23),rapids=(rapids,-22.5),turtle=(turtle,-25),finale=(finale,-21.8))
if __name__=='__main__': render(ALL,sys.argv[1],sys.argv[2].split(',') if len(sys.argv)>2 else None)
