"""第一章五首曲子（Claude 作曲，2026-12-26；分段是用户 12-26 18:02 同意的）。用法：python3 music.py 输出目录 [只做哪几首]
两个主题：2D 版的老旋律《林间出发》（G 大调，O1）和新主题「出发」（C 大调，M1）。
  gate 石门和林间空地 = O1 轻快；boulder 推巨石 = O1 搬到低音，一步一顿；bridge 吊桥和起风 = M1 的小调碎片，留空给风声；
  deer 苔鹿林间 = M1 换成会飘的和弦；finale 过关 = M1 完整唱一遍。"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from inst import *
CH={k:[nt(x) for x in v.split()] for k,v in {'C':'C3 G3 C4 E4','G/B':'B2 G3 B3 D4','Am7':'A2 E3 G3 C4','Em':'E2 B2 G3 B3','F':'F2 C3 A3 C4','C/E':'E2 C3 G3 C4','Dm7':'D3 A3 C4 F4','G7s':'G2 D3 F3 C4','G7':'G2 D3 F3 B3','G':'G2 D3 G3 B3','C/G':'G2 E3 G3 C4','C7':'C3 G3 Bb3 E4',
 'FM9':'F2 C3 E3 G3','G/F':'F2 D3 G3 B3','Am9':'A2 E3 G3 B3','Em7':'E2 B2 D3 G3','Dm9':'D3 A3 C4 E4','BbM7':'Bb2 F3 A3 D4','D':'D3 A3 D4 F#4','Em_':'E3 B3 E4 G4','Am':'A2 E3 A3 C4','F_':'F2 C3 F3 A3','Dm':'D3 A3 D4 F4','E7s':'E2 B2 D3 A3','E7':'E2 B2 D3 G#3'}.items()}
O1='G4:.75 B4:.75 D5:1.25 E5:1.25 | D5:.75 B4:.75 A4:1.25 B4:1.25 | B4:.75 D5:.75 E5:1.25 G5:1.25 | E5:.75 D5:.75 B4:1.25 A4:1.25 | G4:.75 B4:.75 D5:1.25 B4:1.25 | A4:.75 C5:.75 E5:1.25 C5:1.25 | D5:.75 E5:.75 A4:1.25 B4:1.25 | B4:.75 A4:.75 G4:2.5'
M1='G4:1 C5:1 E5:1.5 D5:.5 | D5:1 B4:.5 C5:.5 D5:2 | E5:1 G5:1 A5:1.5 G5:.5 | G5:1.5 E5:.5 B4:2 | A4:1 C5:1 F5:1.5 E5:.5 | E5:1 D5:.5 C5:.5 G4:2 | A4:1 C5:1 D5:1 F5:1 | E5:1 D5:2 r:1'
M1w='G4:1 C5:1 E5:1 | D5:3 | D5:1 B4:1 C5:1 | D5:3 | E5:1 G5:1 A5:1 | G5:3 | G5:2 E5:1 | B4:3 | A4:1 C5:1 F5:1 | E5:3 | E5:1 D5:1 C5:1 | G4:3 | A4:1 C5:1 D5:1 | F5:3 | E5:3 | D5:3'
def gate():
    """石门和林间空地：吉他带路，木琴踩碎步；第二遍长笛唱、单簧管应和；中间一段弦乐抬起来看远处"""
    q=60/96; A='G D Em_ C G Am D G'.split(); B='Em_ C G D Em_ Am C D'.split(); bs=['G','G']+A+A+B; m=mk(len(bs)*4,q,.26,2.2)
    def f(i,c,t,w,h):
        n=CH[c]; L=0 if i<10 else 1 if i<18 else 2
        m.add(dbass(low(n[0]),.9,.72),t); m.add(dbass(n[1]-(12 if n[1]>52 else 0),.7,.52),t+2*q); strum(m,n,t+q); strum(m,n,t+3*q)
        for k,p in enumerate((0,2,1,3,2,3,1,2)): m.add(marimba(n[p]+12+(12 if n[p]<48 else 0),.8,(.26 if k%2 else .17)+.03*min(L,1),.5),t+k*.5*q+J(.004),.38,1.)
        for k in range(8): m.add(shaker((.42 if k%2 else .18)*(.6+.3*min(L,1)),.07),t+k*.5*q,.5,.4)
        m.add(block(.30,840),t+1.5*q,-.55,.7)
        if i%2: m.add(block(.22,1060),t+3.5*q,-.55,.7)
        if L: pad(m,[x+12 for x in n[1:]],t,4*q,.40 if L==1 else .56,1800+300*(L-1),.6)
        if i in(9,17,25): m.add(glock(n[2]+24,2.2,.16),t+3*q,.6,1.6)
    bars(m,bs,q,4,f)
    line(m,O1,8,q,lambda x,t,d,v:(m.add(guitar(x+12,min(1.6,d+.3),1.12*v),t,.05,1.1),m.add(celesta(x+12,1.4,.16*v),t,.15,1.4)))
    line(m,O1,40,q,lambda x,t,d,v:(m.add(flute(x+12,d*.86,.60*v),t,-.12,1.2),m.add(guitar(x+12,min(1.6,d+.3),.72*v),t,.1,1.)))
    line(m,'r:2 D4:1 E4:1 | F#4:3 r:1 | r:2 G4:1 F#4:1 | E4:3 r:1 | r:2 D4:1 B3:1 | C4:2 E4:2 | F#4:2 D4:2 | B3:4',40,q,lambda x,t,d,v:m.add(clar(x,d*.92,.52*v),t,.25,1.1))
    line(m,'B4:1.5 G4:.5 B4:1 E5:1 | D5:1 C5:.5 B4:.5 G4:2 | B4:1.5 D5:.5 G5:1 D5:1 | E5:.5 D5:.5 B4:1 A4:2 | B4:1.5 G4:.5 B4:1 E5:1 | E5:1 D5:.5 C5:.5 A4:2 | C5:1 D5:1 E5:1 G5:1 | A5:1.5 G5:.5 F#5:1 D5:1',72,q,
         lambda x,t,d,v:(m.add(strings(x+12,d*.97,1.0*v,.16,.6,2900),t,-.22,1.1),m.add(clar(x,d*.92,.60*v),t,.12,1.1),m.add(guitar(x+12,min(1.6,d+.3),.42*v),t,.2,1.)))
    return m
def boulder():
    """推巨石：老旋律给低音单簧管和大提琴，定鼓一步一顿；木琴在换气的地方探头；最后一遍长笛从上面飘过来"""
    q=60/84; A='G D Em_ C G Am D G'.split(); B='Em_ Em_ C C Am Am D D'.split(); bs=A+B+A; m=mk(len(bs)*4,q,.26,2.3)
    def f(i,c,t,w,h):
        n=CH[c]; L=i//8; r=low(n[0]); r2=n[1]-(12 if n[1]>52 else 0)
        m.add(timp(r if r<50 else r-12,1.5,.50+.10*(L==1)),t,0,.9); m.add(dbass(r,.8,.80),t); m.add(dbass(r2,.7,.62),t+2*q); m.add(timp(r2 if r2<50 else r2-12,1.1,.26),t+2*q,0,.9)
        for k in(1,3):
            for x in n[1:]: m.add(pizz(x+(12 if x<55 else 0),.35,.42),t+k*q+J(.004),-.3+.1*(x%3))
        for k in(1.5,3.5): m.add(shaker(.30,.08),t+k*q,.45,.5)
        pad(m,[x+12 for x in n[1:]] if L!=1 else n[1:]+[n[1]+12],t,4*q,.30+.16*(L==1),1200+400*(L==1),.5)
        if i%2==1 and L!=1: m.add(marimba(n[2]+24,.7,.40,.6),t+3*q,.42,1.2); m.add(marimba(n[3]+24,.7,.36,.6),t+3.5*q,.48,1.2)
        if i==15: m.add(swell(3*q,1.2),t+q,0,.8)
    bars(m,bs,q,4,f)
    K='G3:.75 B3:.75 D4:1 r:.5 E4:1 | D4:.75 B3:.75 A3:2 r:.5 | B3:.75 D4:.75 E4:1 r:.5 G4:1 | E4:.75 D4:.75 B3:2 r:.5 | G3:.75 B3:.75 D4:1 r:.5 B3:1 | A3:.75 C4:.75 E4:1 r:.5 C4:1 | D4:.75 E4:.75 A3:1 r:.5 B3:1 | B3:.75 A3:.75 G3:2 r:.5'
    K2='E3:1 G3:1 B3:1.5 r:.5 | E4:1 D4:1 B3:1.5 r:.5 | E3:1 G3:1 C4:1.5 r:.5 | E4:1 D4:1 C4:1.5 r:.5 | A3:1 C4:1 E4:1.5 r:.5 | G4:1 E4:1 C4:1.5 r:.5 | D4:1 E4:1 F#4:1 G4:1 | A4:3 r:1'
    lo=lambda x,t,d,v:(m.add(clar(x,d*.80,1.10*v),t,.08,1.),m.add(cello(x,d*.82,.62*v,.05),t,-.15,1.))
    line(m,K,0,q,lo); line(m,K2,32,q,lambda x,t,d,v:(lo(x,t,d,v),m.add(horn(x+12 if x<60 else x,d*.85,.42*v),t,.25,1.2))); line(m,K,64,q,lo)
    line(m,O1,64,q,lambda x,t,d,v:m.add(flute(x+12,d*.82,.30*v),t,-.3,1.5))
    return m
def bridge():
    """吊桥和起风：主题只剩碎片，低处拨奏一颗一颗地数，高处弦乐绷着。故意留空，让风声听得清"""
    q=60/84; bs='Am Am F_ F_ Dm Dm E7s E7 Am Am F_ F_ Dm Dm E7s E7 Am Am'.split()+['F_','E7s']; m=mk(len(bs)*3,q,.44,3.2)
    def f(i,c,t,w,h):
        n=CH[c]; m.add(pizz(low(n[0]),.6,.80),t,-.1,1.1); m.add(pizz(n[1],.45,.42),t+q,.15,1.1); m.add(pizz(n[1],.45,.34),t+2*q,-.2,1.1)
        if i%2==0: m.add(timp(low(n[0]) if low(n[0])<50 else n[0]-12,1.6,.24),t,0,1.2); m.add(strings(n[3]+24,6*q,.22,2.0,1.6,2600),t,.35,1.5); m.add(strings(n[2]+12,6*q,.46,1.6,1.5,1000),t,-.3,1.3); m.add(strings(n[1]+12,6*q,.42,1.6,1.5,900),t,.1,1.3)
        else: m.add(harp(n[2]+12,2.6,.34),t+1.5*q,.4,1.5); m.add(harp(n[3]+12,2.6,.28),t+2.5*q,.5,1.5)
    bars(m,bs,q,3,f)
    line(m,'E4:1 A4:1 C5:1 | B4:3 | r:3 | A4:1 C5:2 | D5:1 F5:1 E5:1 | D5:3 | r:3 | B4:1 G#4:2 | E4:1 A4:1 C5:1 | E5:3 | r:3 | C5:1 A4:2 | A4:1 D5:1 F5:1 | E5:1 D5:2 | r:3 | G#4:1 B4:2 | C5:1 B4:1 A4:1 | E4:3 | r:3 | r:3',0,q,
         lambda x,t,d,v:(m.add(celesta(x+12,2.6,.48*v),t,.15,1.5),m.add(clar(x,d*.92,.52*v),t,-.2,1.3)),phrase=12)
    return m
def deer():
    """苔鹿林间：八音盒一颗一颗点亮，竖琴在缝里回答，后半段长笛轻轻靠近"""
    q=60/80; bs=['FM9','FM9']+'FM9 FM9 G/F G/F Am9 Am9 Em7 Em7 Dm9 Dm9 Am9 Am9 BbM7 BbM7 G/F G/F'.split()+'Dm9 Dm9 Em7 Em7 FM9 FM9 G/F G/F'.split(); m=mk(len(bs)*3,q,.52,3.8)
    def f(i,c,t,w,h):
        n=CH[c]; odd=i%2
        if not odd: m.add(bass(low(n[0]),5*q,.30),t); pad(m,[x+12 for x in n[1:]],t,6*q,.50,1150,1.6); m.add(strings(n[3]+24,6*q,.16,2.2,1.8,3200),t,.5,1.6)
        for k,p in enumerate((1,2,3) if not odd else (3,2,3)): m.add(harp(n[p]+(12 if not odd or k<1 else 24),3.,.40 if not odd else .34),t+(k+(.5 if odd else 0))*q+J(.01),-.45+.2*k,1.4)
        if i%4==3: m.add(glock(n[2]+36 if n[2]+36<98 else n[2]+24,2.8,.10),t+2.5*q,.65,2.2)
        if i%4==1: m.add(marimba(n[1]+12,1.4,.20,.2),t+1.5*q,-.6,2.); m.add(marimba(n[2]+12,1.4,.16,.2),t+2*q,-.6,2.)
    bars(m,bs,q,3,f)
    line(m,M1w,6,q,lambda x,t,d,v:(m.add(celesta(x+12,3.,.56*v),t,.12,1.5),m.add(flute(x,d*.94,.27*v),t+.01,-.25,1.6) if t>30*q else 0),phrase=12)
    line(m,'F5:2 E5:1 | C5:3 | G5:2 D5:1 | E5:3 | A5:2 G5:1 | E5:3 | D5:1 E5:1 G5:1 | D5:3',54,q,lambda x,t,d,v:(m.add(flute(x,d*.95,.50*v),t,-.18,1.5),m.add(celesta(x+12,3.,.26*v),t+.02,.3,1.6)),phrase=12)
    return m
def finale():
    """过关：竖琴起头，长笛唱主题；中间弦乐抬上去；最后圆号、弦乐、钟琴一起把主题唱完"""
    q=60/76; H='C G/B Am7 Em F C/E Dm7'.split(); bs=['C','F']+H+['G7s G7']+['F','G','Em7','Am7','Dm7','G7','C','C7']+['F','C/E','Dm7','G7s G7']+['C','Am7','Dm7 G7','C']; m=mk(len(bs)*4,q,.42,3.4)
    def f(i,c,t,w,h):
        n=CH[c]; L=0 if i<2 else 1 if i<6 else 2 if i<10 else 3
        for k,p in enumerate((0,1,2,3,2,3,2,1)[:int(w*2)]): m.add(harp(n[p]+(12 if p else 0),2.8,.60 if k==0 else .40+.03*(k%3)),t+k*.5*q+J(.007),-.38+.1*k,1.1)
        m.add(bass(low(n[0]),w*q*.85,.36+.04*L),t); pad(m,[x+12 for x in n[1:]],t,w*q,.26+.13*L,1300+350*L,.9)
        if L==3 and h:
            m.add(glock(n[3]+24,2.6,.13),t+2*q,.55,1.7)
            if i%2==0: m.add(timp(low(n[0]) if low(n[0])<50 else n[0]-12,2.2,.36),t,0,1.)
        if i in(9,17,21) and h: m.add(swell(2.5*q,1.),t+1.5*q,0,1.)
    bars(m,bs,q,4,f)
    line(m,M1,8,q,lambda x,t,d,v:(m.add(flute(x,d*.95,.62*v),t,-.08,1.2),m.add(celesta(x+12,2.2,.16*v),t,.32,1.5)))
    line(m,'r:1 C4:1 A3:2 | r:1 G3:1 E3:2 | F3:2 A3:2 | G3:4',24,q,lambda x,t,d,v:m.add(clar(x,d*.96,.44*v),t,.28,1.2))
    line(m,'C6:1.5 B5:.5 A5:1 F5:1 | D5:1 G5:1 B5:2 | B5:1.5 A5:.5 G5:1 E5:1 | C5:1 E5:1 A5:2 | A5:1.5 G5:.5 F5:1 D5:1 | F5:1 E5:.5 D5:.5 G5:2 | E5:1 G5:1 C6:1.5 G5:.5 | G5:1 A5:1 Bb5:2',40,q,
         lambda x,t,d,v:(m.add(strings(x,d*.98,1.45*v,.2,.8,3000),t,-.2,1.1),m.add(flute(x,d*.95,.40*v),t,.1,1.2),m.add(celesta(x+12,2.4,.16*v),t,.35,1.5)))
    line(m,'F4:2 A4:2 | B4:2 G4:2 | G4:2 B4:2 | A4:2 E4:2 | F4:2 A4:2 | B4:2 D4:2 | C4:2 E4:2 | E4:2 G4:2',40,q,lambda x,t,d,v:m.add(horn(x,d*.95,.46*v),t,.25,1.3))
    line(m,'A4:1 C5:1 F5:1.5 E5:.5 | E5:1 D5:.5 C5:.5 G4:2 | A4:1 C5:1 D5:1 F5:1 | E5:1 D5:2 r:1 | G4:1 C5:1 E5:1.5 G5:.5 | C6:2 B5:1 A5:1 | A5:1 G5:.5 F5:.5 E5:1 D5:1 | C5:4',72,q,
         lambda x,t,d,v:(m.add(strings(x+(12 if x<72 else 0),d*.98,1.05*v,.2,.8,3200),t,-.25,1.1),m.add(horn(x-(0 if x<77 else 12),d*.95,.62*v),t,.2,1.2),m.add(flute(x,d*.96,.42*v),t,0,1.2),m.add(celesta(x+12,2.6,.20*v),t,.35,1.5)))
    return m
ALL=dict(gate=(gate,-23),boulder=(boulder,-23.5),bridge=(bridge,-26),deer=(deer,-24.5),finale=(finale,-21.8))
if __name__=='__main__': render(ALL,sys.argv[1],sys.argv[2].split(',') if len(sys.argv)>2 else None)
