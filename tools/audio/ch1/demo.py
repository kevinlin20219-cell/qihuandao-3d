"""第一章主旋律小样（Claude 作曲，2026-12-26），给用户挑感觉。用法：python3 demo.py 输出目录 [只做哪几条]
新主题「出发」（C 大调，开头四个音 G C E D）做成两种感觉：1a 温暖、1b 神秘；1c 是 2D 版第一章的《林间出发》重新编配。"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from inst import *
CH={k:[nt(x) for x in v.split()] for k,v in {'C':'C3 G3 C4 E4','G/B':'B2 G3 B3 D4','Am7':'A2 E3 G3 C4','Em':'E2 B2 G3 B3','F':'F2 C3 A3 C4','C/E':'E2 C3 G3 C4','Dm7':'D3 A3 C4 F4','G7s':'G2 D3 F3 C4','G7':'G2 D3 F3 B3','G':'G2 D3 G3 B3',
 'FM9':'F2 C3 E3 G3','G/F':'F2 D3 G3 B3','Am9':'A2 E3 G3 B3','Em7':'E2 B2 D3 G3','Dm9':'D3 A3 C4 E4','BbM7':'Bb2 F3 A3 D4','D':'D3 A3 D4 F#4','Em_':'E3 B3 E4 G4','C_':'C3 G3 C4 E4','G_':'G2 D3 G3 B3','Am_':'A2 E3 A3 C4'}.items()}
M1='G4:1 C5:1 E5:1.5 D5:.5 | D5:1 B4:.5 C5:.5 D5:2 | E5:1 G5:1 A5:1.5 G5:.5 | G5:1.5 E5:.5 B4:2 | A4:1 C5:1 F5:1.5 E5:.5 | E5:1 D5:.5 C5:.5 G4:2 | A4:1 C5:1 D5:1 F5:1 | E5:1 D5:2 r:1'
M1e='G4:1 C5:1 E5:1.5 G5:.5 | C6:2 B5:1 A5:1 | A5:1 G5:.5 F5:.5 E5:1 D5:1 | C5:4'
M1w='G4:1 C5:1 E5:1 | D5:3 | D5:1 B4:1 C5:1 | D5:3 | E5:1 G5:1 A5:1 | G5:3 | G5:2 E5:1 | B4:3 | A4:1 C5:1 F5:1 | E5:3 | E5:1 D5:1 C5:1 | G4:3 | A4:1 C5:1 D5:1 | F5:3 | E5:3 | D5:3'
O1='G4:.75 B4:.75 D5:1.25 E5:1.25 | D5:.75 B4:.75 A4:1.25 B4:1.25 | B4:.75 D5:.75 E5:1.25 G5:1.25 | E5:.75 D5:.75 B4:1.25 A4:1.25 | G4:.75 B4:.75 D5:1.25 B4:1.25 | A4:.75 C5:.75 E5:1.25 C5:1.25 | D5:.75 E5:.75 A4:1.25 B4:1.25 | B4:.75 A4:.75 G4:2.5'
def warm():
    """温暖：竖琴慢慢拨，长笛唱，弦乐从第二句托上来，最后圆号一样的单簧管垫在下面"""
    q=60/74; bars=['C','G/B','Am7','Em','F','C/E','Dm7','G7s G7','C','Am7','Dm7 G7','C']; m=mk(48,q,.40,3.2)
    for i,c in enumerate(bars):
        cs=c.split(); w=4/len(cs); L=0 if i<4 else 1 if i<8 else 2
        for j,s in enumerate(cs):
            t=(i*4+j*w)*q; n=CH[s]; up=[0,1,2,3,2,3,2,1] if w==4 else [0,1,2,3]
            for k,p in enumerate(up): m.add(harp(n[p]+(12 if p else 0),2.8,.60 if k==0 else .40+.03*(k%3)),t+k*.5*q+J(.007),-.38+.1*k,1.1)
            m.add(bass(n[0],w*q*.8,.34),t); pad(m,[x+12 for x in n[1:]],t,w*q,.40+.12*L,1400+450*L,1.0)
        if i==7: m.add(swell(2*q,.7),(i*4+2)*q,0,1.)
        if L==2: m.add(glock(CH[cs[0]][3]+24,2.6,.12),(i*4+2)*q,.55,1.7)
    line(m,M1,0,q,lambda x,t,d,v:(m.add(flute(x,d*.95,.60*v),t,-.08,1.2),m.add(celesta(x+12,2.2,.15*v),t,.32,1.5) if t>4*4*q else 0))
    line(m,M1e,32,q,lambda x,t,d,v:(m.add(strings(x,d*.98,1.35*v,.22,.8,3000),t,-.22,1.1),m.add(flute(x,d*.96,.42*v),t,.05,1.2),m.add(celesta(x+12,2.6,.20*v),t,.35,1.5)))
    line(m,'r:1 G3:1 C4:1 B3:1 | A3:2 G3:2 | r:4 | r:4 | r:1 C4:1 A3:2 | r:1 G3:1 E3:2 | F3:2 A3:2 | G3:4 | E4:2 G4:2 | E4:2 C4:2 | F4:2 G4:1 F4:1 | E4:4',0,q,lambda x,t,d,v:m.add(clar(x,d*.96,.40*v),t,.28,1.2) if t>15*q else None)
    return m
def myst():
    """神秘：同一串音，和弦换成会飘的那种；八音盒一个一个点亮，低处有很轻的弦乐，竖琴在缝里回答"""
    q=60/80; bars='FM9 FM9 G/F G/F Am9 Am9 Em7 Em7 Dm9 Dm9 Am9 Am9 BbM7 BbM7 G/F G/F FM9'.split(); m=mk(51,q,.52,3.8)
    for i,c in enumerate(bars):
        t=i*3*q; n=CH[c]; odd=i%2
        if not odd: m.add(bass(n[0],5*q,.30),t); pad(m,[x+12 for x in n[1:]],t,6*q if i<16 else 3*q,.50,1150,1.6); m.add(strings(n[3]+24,6*q if i<16 else 3*q,.16,2.2,1.8,3200),t,.5,1.6)
        for k,p in enumerate((1,2,3) if not odd else (3,2,3)): m.add(harp(n[p]+(12 if not odd or k<1 else 24),3.,.40 if not odd else .34),t+(k+(.5 if odd else 0))*q+J(.01),-.45+.2*k,1.4)
        if i%4==3: m.add(glock(n[2]+36 if n[2]+36<98 else n[2]+24,2.8,.10),t+2.5*q,.65,2.2)
        if i%4==1: m.add(marimba(n[1]+12,1.4,.20,.2),t+1.5*q,-.6,2.); m.add(marimba(n[2]+12,1.4,.16,.2),t+2*q,-.6,2.)
    line(m,M1w,0,q,lambda x,t,d,v:(m.add(celesta(x+12,3.,.56*v),t,.12,1.5),m.add(flute(x,d*.94,.27*v),t+.01,-.25,1.6) if t>23.5*q else 0),phrase=12)
    m.add(celesta(nt('C6'),3.4,.40),48*q,.1,1.6); m.add(celesta(nt('G5'),3.4,.26),49*q,.2,1.6); m.add(celesta(nt('B6'),3.4,.20),50*q,.3,1.8)
    return m
def old():
    """轻快：2D 版《林间出发》，吉他带路，木琴和拨奏踩着碎步，第二遍长笛进来，单簧管在下面应和"""
    q=60/96; bars='G_ D Em_ C_ G_ Am_ D G_'.split()*2; m=mk(64,q,.26,2.2)
    for i,c in enumerate(bars):
        t=i*4*q; n=CH[c]; L=i//8
        m.add(dbass(n[0] if n[0]>=40 else n[0]+0,.9,.72),t); m.add(dbass(n[1]-(12 if n[1]>52 else 0),.7,.52),t+2*q)
        for b in(1,3):
            for z,x in enumerate(n[1:]): m.add(guitar(x+(12 if x<55 else 0),.55,.33),t+b*q+z*.012+J(.003),-.35,.9)
        for k,p in enumerate((0,2,1,3,2,3,1,2)): m.add(marimba(n[p]+12+(12 if n[p]<48 else 0),.8,(.26 if k%2 else .17)+.04*L,.5),t+k*.5*q+J(.004),.38,1.)
        for k in range(8): m.add(shaker((.42 if k%2 else .18)*(.7+.3*L),.07),t+k*.5*q,.5,.4)
        m.add(block(.30,840),t+1.5*q,-.55,.7); m.add(block(.22,1060),t+3.5*q,-.55,.7) if i%2 else None
        if L: pad(m,[x+12 for x in n[1:]],t,4*q,.42,1800,.6)
        if i in(7,15): m.add(glock(n[2]+24,2.2,.16),t+3*q,.6,1.6)
    line(m,O1,0,q,lambda x,t,d,v:(m.add(guitar(x+12,min(1.6,d+.3),1.12*v),t,.05,1.1),m.add(celesta(x+12,1.4,.16*v),t,.15,1.4)))
    line(m,O1,32,q,lambda x,t,d,v:(m.add(flute(x+12,d*.86,.60*v),t,-.12,1.2),m.add(guitar(x+12,min(1.6,d+.3),.72*v),t,.1,1.)))
    line(m,'r:2 D4:1 E4:1 | F#4:3 r:1 | r:2 G4:1 F#4:1 | E4:3 r:1 | r:2 D4:1 B3:1 | C4:2 E4:2 | F#4:2 D4:2 | B3:4',32,q,lambda x,t,d,v:m.add(clar(x,d*.92,.52*v),t,.25,1.1))
    return m
ALL={'1a':(warm,-22.5),'1b':(myst,-23.5),'1c':(old,-22.5)}
if __name__=='__main__': render(ALL,sys.argv[1],sys.argv[2].split(',') if len(sys.argv)>2 else None)
