"""第二章主旋律小样（Claude 作曲，2026-12-26），给用户挑感觉。用法：python3 demo.py 输出目录 [只做哪几条]
新主题「跟着水走」（A 大调，开头四个音 E C# E A）做成两种感觉：2a 轻快、2b 温柔（隔着河一问一答）；2c 是 2D 版第二章的《河岸水纹》重新编配。"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','ch1'))
from inst import *
CH={k:[nt(x) for x in v.split()] for k,v in {'A':'A2 E3 A3 C#4','E/G#':'G#2 E3 B3 E4','F#m':'F#2 C#3 A3 C#4','D':'D3 A3 D4 F#4','A/C#':'C#3 A3 C#4 E4','Bm7':'B2 F#3 A3 D4','E7s':'E2 B2 D3 A3','E7':'E2 B2 D3 G#3','C#m':'C#3 G#3 C#4 E4','E':'E2 B2 G#3 B3','F#m7':'F#2 C#3 E3 A3','DM7':'D3 A3 C#4 F#4',
 'Eb':'Eb3 Bb3 Eb4 G4','Cm':'C3 G3 C4 Eb4','Ab':'Ab2 Eb3 Ab3 C4','Bb':'Bb2 F3 Bb3 D4','Bbs':'Bb2 F3 Bb3 Eb4','Fm':'F2 C3 F3 Ab3','Gm':'G2 D3 G3 Bb3'}.items()}
M2='E5:.5 C#5:.5 E5:.5 A5:1.5 G#5:.5 F#5:.5 | E5:1.5 B4:.5 E5:2 | F#5:.5 E5:.5 C#5:.5 A4:1.5 C#5:.5 E5:.5 | F#5:3 r:1 | E5:.5 C#5:.5 E5:.5 A5:1.5 B5:.5 C#6:.5 | B5:1 A5:.5 F#5:1.5 D5:1 | E5:.5 F#5:.5 A5:1 B5:1 A5:.5 F#5:.5 | G#5:2 E5:1 r:1'
M2b='E5:.5 C#5:.5 E5:.5 A5:1.5 G#5:.5 F#5:.5 | E5:1.5 B4:.5 E5:2 | F#5:.5 E5:.5 C#5:.5 A4:1.5 C#5:.5 F#5:.5 | G#5:1.5 E5:.5 C#5:2 | D5:.5 F#5:.5 A5:1 D6:1 C#6:.5 B5:.5 | C#6:1 A5:1 B5:.5 A5:.5 F#5:1 | E5:.5 G#5:.5 B5:1 A5:.5 G#5:.5 F#5:.5 G#5:.5 | A5:3 r:1'
O2='D5:1 B4:2 A4:1 F#4:2 | B4:1 A4:2 F#4:1 D4:2 | G4:1 B4:2 D5:1 B4:2 | A4:1 F#4:2 E4:1 A4:2 | E4:1 G4:2 B4:1 D5:2 | F#4:1 A4:2 C#5:1 A4:2 | B4:1 D5:2 B4:1 G4:2 | A4:1 F#4:2 E4:1 D4:2'
def brisk():
    """轻快：木琴像溪水一路往前跑，吉他扫弦，长笛唱主旋律，第二遍单簧管在低八度跟着"""
    q=60/112; bars=['A','A','A','E/G#','F#m','D','A/C#','Bm7','E7s','E7','A','E/G#','F#m','C#m','D','A/C# Bm7','E7','A']; m=mk(72,q,.26,2.2)
    for i,c in enumerate(bars):
        cs=c.split(); w=4/len(cs); L=0 if i<2 else 1 if i<10 else 2
        for j,s in enumerate(cs):
            t=(i*4+j*w)*q; n=CH[s]; r=(0,2,3,2,1,3,2,3)[:int(w*2)]
            for k,p in enumerate(r): m.add(marimba(n[p]+12+(12 if n[p]<46 else 0),.8,(.50 if k%4==0 else .30),.55),t+k*.5*q+J(.004),.32-.05*(k%4),1.)
            if L:
                m.add(dbass(n[0] if n[0]>39 else n[0]+12,.8,.72),t); m.add(dbass(n[1]-(12 if n[1]>52 else 0),.6,.48),t+(1.5 if w==4 else 1)*q); m.add(dbass(n[0] if n[0]>39 else n[0]+12,.6,.52),t+2.5*q) if w==4 else None
                for b in(np.arange(w)[1::2]):
                    for z,x in enumerate(n[1:]): m.add(guitar(x+(12 if x<55 else 0),.42,.34),t+b*q+z*.010+J(.003),-.38,.9)
                pad(m,[x+12 for x in n[1:]],t,w*q,.26+.10*L,1500+300*L,.5)
        for k in range(8): m.add(shaker((.5 if k%2 else .2)*(.5+.25*L),.065),(i*4+k*.5)*q,.5,.4)
        if L: m.add(block(.26,900),(i*4+2.5)*q,-.55,.7)
        if i in(9,17): m.add(glock(CH[cs[0]][3]+24,2.2,.18),(i*4+2)*q,.6,1.6)
    line(m,M2,8,q,lambda x,t,d,v:m.add(flute(x,d*.86,.84*v),t,-.1,1.1))
    line(m,M2b,40,q,lambda x,t,d,v:(m.add(flute(x,d*.86,.76*v),t,-.1,1.1),m.add(clar(x-12,d*.84,.54*v),t,.2,1.),m.add(marimba(x+12 if x<84 else x,.7,.20*v),t,.4,1.2)))
    return m
def across():
    """温柔：左岸单簧管问一句，右岸长笛隔着水答一句；最后两件乐器走到一起"""
    q=60/74; bars=['F#m7','DM7','A/C#','E','F#m7','Bm7','D','E7s E7','A','F#m7','D E7','A']; m=mk(48,q,.44,3.4)
    for i,c in enumerate(bars):
        cs=c.split(); w=4/len(cs); L=1 if i>=8 else 0
        for j,s in enumerate(cs):
            t=(i*4+j*w)*q; n=CH[s]
            for k,p in enumerate((0,1,2,3,2,1,2,3)[:int(w*2)]): m.add(piano(n[p]+(12 if p and n[p]<57 else 0),1.6*q,(.50 if k==0 else .34)+.05*L),t+k*.5*q+J(.007),-.18+.05*k,1.1)
            pad(m,[x+12 for x in n[1:]],t,w*q,.36+.16*L,1250+500*L,1.2); m.add(bass(n[0] if n[0]>39 else n[0]+12,w*q*.85,.26),t)
    C='E4:.5 C#4:.5 E4:1 A4:2 | r:4 | A4:1 G#4:.5 F#4:.5 E4:2 | r:4 | E4:.5 C#4:.5 E4:1 A4:1 C#5:1 | r:4 | F#4:1 A4:1 D5:1 C#5:.5 B4:.5 | A4:2 G#4:2 | C#5:.5 A4:.5 C#5:1 E5:2 | E5:1 C#5:1 A4:2 | D5:2 B4:2 | C#5:4'
    F='r:4 | r:1 E5:.5 C#5:.5 E5:.5 A5:1.5 | r:4 | r:1 F#5:.5 E5:.5 B4:2 | r:4 | D5:1 F#5:1 A5:1.5 F#5:.5 | r:4 | r:.5 B5:.5 A5:1 G#5:2 | E5:.5 C#5:.5 E5:1 A5:2 | G#5:1 F#5:1 E5:2 | F#5:1 A5:1 B5:1 G#5:1 | A5:4'
    line(m,C,0,q,lambda x,t,d,v:m.add(clar(x,d*.96,.92*v),t,-.5 if t<31*q else -.2,1.))
    line(m,F,0,q,lambda x,t,d,v:m.add(flute(x,d*.96,.50*v if t<31*q else .56*v),t,.5 if t<31*q else .2,2. if t<31*q else 1.3))
    return m
def old():
    """流动：2D 版《河岸水纹》，钢琴一圈一圈往前流，第二遍大提琴一样的弦乐和长笛进来。比 2D 版高半个音"""
    e=60/160; tr=1; bars='Eb Cm Ab Bb Fm Gm Ab Bbs'.split()*2; m=mk(108,e,.38,3.); ring=lambda n,k:n[(0,1,2,3,2,1)[k]]
    for i in range(18):
        t=i*6*e; n=CH[bars[i-1] if 1<=i<17 else 'Eb']; L=0 if i<9 else 1
        for k in range(6): x=ring(n,k); m.add(piano(x+(12 if k and x<54 else 0),2.2*e,(.46 if k==0 else .28)+.04*L),t+k*e+J(.006),-.25+.06*k,1.1)
        m.add(bass(n[0] if n[0]>39 else n[0]+12,5*e,.26+.08*L),t)
        if i%4==2: m.add(celesta(n[3]+24,2.2,.12),t+2*e,.55,1.9); m.add(celesta(n[2]+24,2.2,.09),t+5*e,-.5,1.9)
        if L: pad(m,[x+(12 if x<60 else 0) for x in n[1:]],t,6*e,.46,1600,.8)
    line(m,O2,6,e,lambda x,t,d,v:(m.add(piano(x+tr+12,d+.35,.80*v,False),t,.1,1.2),m.add(piano(x+tr,d+.2,.34*v),t+.008,.05,1.1)),phrase=12)
    line(m,O2.replace('E4:1 D4:2','E4:1 D4:8'),54,e,lambda x,t,d,v:(m.add(piano(x+tr+12,min(3,d+.35),.66*v,False),t,.12,1.2),m.add(flute(x+tr+12,d*.95,.34*v),t+.01,-.2,1.4),m.add(strings(x+tr,d*.98,.95*v,.2,.7,2300),t,-.3,1.1)),phrase=12)
    m.add(piano(nt('Eb6'),3.,.36),102*e+1.5*e,.2,1.5); return m
ALL={'2a':(brisk,-22.5),'2b':(across,-23.),'2c':(old,-22.5)}
if __name__=='__main__': render(ALL,sys.argv[1],sys.argv[2].split(',') if len(sys.argv)>2 else None)
