"""第三章八首曲子（Claude 作曲，2026-12-25）。同一个主题「星光湖」（D 大调）变着用。用法：python3 music.py 输出目录 [只做哪几首]
每首写出 wav + 长度（小节总长，尾巴的余音不算），程序让下一遍在余音里开始，首尾相接。"""
import sys, json, os
from synth import *
import soundfile as sf
N={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def nt(s): return N[s[:-1]]+12*(int(s[-1])+1)
def seq(txt):
    """'A4:1 D5:1 r:1' → [(音, 起拍, 拍数)]"""
    t=0; o=[]
    for w in txt.split():
        a,b=w.split(':'); b=float(b)
        if a!='r': o.append((nt(a),t,b))
        t+=b
    return o,t
A1='A4:1 D5:1 F#5:1  E5:2 D5:1  B4:1 D5:1 E5:1  A4:3  A4:1 D5:1 F#5:1  A5:2 F#5:1  E5:1 F#5:.5 E5:.5 C#5:1  D5:3'
A2='A4:1 D5:1 F#5:1  E5:2 D5:1  B4:1 D5:1 E5:1  F#5:3  G5:1 F#5:1 E5:1  D5:2 B4:1  A4:1 B4:1 C#5:1  D5:3'
B1='B5:2 A5:1  F#5:1 E5:1 D5:1  E5:2 F#5:1  B4:3  G5:2 F#5:1  E5:1 D5:1 B4:1  A4:1 B4:1 C#5:1  D5:3'
CH={'D':'D3 F#3 A3 D4','A/C#':'C#3 E3 A3 E4','Bm':'B2 F#3 B3 D4','F#m':'F#2 C#3 A3 C#4','G':'G2 D3 B3 D4','D/F#':'F#2 D3 A3 D4','Em7':'E2 B2 G3 D4','A7':'A2 E3 G3 C#4','A7s':'A2 E3 G3 D4','Gm6':'G2 D3 A#3 E4','Bm7':'B2 F#3 A3 D4','Em':'E2 B2 G3 E4','C':'C3 G3 C4 E4','A':'A2 E3 A3 C#4','B7':'B2 F#3 A3 D#4','D9':'D3 A3 E4 F#4','GM7':'G2 D3 F#3 B3'}
ch=lambda n:[nt(x) for x in CH[n].split()]
HA='D A/C# Bm F#m G D/F# Em7 A7'.split(); HA2='D A/C# Bm F#m G Bm7 A7s D'.split(); HB='G D/F# Em7 Bm Gm6 D/F# A7s D'.split()
P=lambda i,a=.5:a*np.sin(i*2.39)
def night():
    """夜湖：八音盒主题 + 竖琴分解 + 很轻的弦乐。3/4，慢"""
    q=60/74; bars=HA+HA2+HB+HA2; m=Mix(len(bars)*3*q,.42,3.4); m.len=len(bars)*3*q
    for i,c in enumerate(bars):
        t=i*3*q; n=ch(c); up=[n[0],n[1],n[2],n[3],n[2],n[1]]
        for k,x in enumerate(up): m.add(harp(x+(12 if k else 0),2.4,.50 if k else .72),t+k*.5*q+R.normal(0,.006),-.35+.12*k)
        for x in n[1:]: m.add(strings(x+12,3*q,.62,1.1,1.3,1500),t,P(x),1.2)
        m.add(bass(n[0],2.6*q,.42),t)
    for b0,mel,v in((0,A1,.95),(8,A2,.9),(16,B1,1.),(24,A2,.85)):
        for x,b,d in seq(mel)[0]:
            m.add(celesta(x+12,2.6,.62*v),(b0*3+b)*q+R.normal(0,.008),.18,1.3)
            if b0==16: m.add(flute(x,d*q*.96,.34),(b0*3+b)*q,-.22,1.2)
            if b0==24 and d>=2: m.add(glock(x+24,2.4,.16),(b0*3+b+1)*q,.5,1.6)
    return m
def rescue():
    """救援：拨奏的小脚步 + 木鱼，主题碎片给长笛，有点着急但不吓人。4/4"""
    q=60/100; bars='Bm Bm G G Em7 Em7 A7s A7 Bm D/F# G D Em7 G A7s A7 G A Bm Bm Em7 A7 D D'.split(); m=Mix(len(bars)*4*q,.24,2.); m.len=len(bars)*4*q
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); pat=[0,2,1,2,3,2,1,2]
        for k,p in enumerate(pat): m.add(pizz(n[p]+(12 if p else 0),.5,.85 if k%4==0 else .55),t+k*.5*q+R.normal(0,.004),-.3+.1*(k%4))
        m.add(bass(n[0],1.6*q,.55),t); m.add(bass(n[1],1.2*q,.34),t+2.5*q)
        for k in range(8): m.add(shaker(.9 if k%2 else .45),t+k*.5*q,.45,.4)
        for k,v in((1.5,.5),(3,.7),(3.5,.4)): m.add(block(v*.55,740 if k==3 else 930),t+k*q,-.5,.8)
        for x in n[1:]: m.add(strings(x+12,4*q,.42,.5,.8,1700),t,P(x),1.)
    ME='r:1 F#5:.5 E5:.5 D5:1 B4:1  D5:1.5 E5:.5 F#5:2  r:1 G5:.5 F#5:.5 E5:1 D5:1  B4:3 r:1  r:1 E5:.5 F#5:.5 G5:1 B5:1  A5:1.5 G5:.5 F#5:1 E5:1  E5:2 D5:2  C#5:3 r:1'
    MF='B4:1 D5:1 F#5:1.5 E5:.5  D5:1 A4:1 F#5:2  G5:1 F#5:.5 E5:.5 D5:1 B4:1  A4:3 r:1  B4:1 E5:1 G5:1.5 F#5:.5  E5:1 D5:1 B4:2  D5:2 E5:2  E5:3 r:1'
    MG='D5:1 E5:1 G5:1 B5:1  A5:1.5 G5:.5 E5:2  F#5:1 D5:1 B4:2  r:2 F#5:1 A5:1  G5:1.5 F#5:.5 E5:1 D5:1  C#5:1 E5:1 G5:1 E5:1  D5:3 r:1  r:4'
    for b0,mel,ins in((0,ME,'f'),(8,MF,'c'),(16,MG,'f')):
        for x,b,d in seq(mel)[0]:
            at=(b0*4+b)*q; m.add(flute(x,d*q*.92,.62) if ins=='f' else clar(x-0,d*q*.9,.75),at,-.12 if ins=='f' else .2,1.); 
            if ins=='f' and d>=1.5: m.add(celesta(x+12,1.8,.24),at+.5*q,.4,1.4)
    return m
def sorry():
    """道歉：单簧管和竖琴，慢、低、留白多；最后回到温暖的大调"""
    q=60/62; bars='Bm7 GM7 Em7 A7s Bm7 GM7 Em7 A7 G D/F# Em7 D9'.split(); m=Mix(len(bars)*4*q,.40,3.2); m.len=len(bars)*4*q
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c)
        for k,p in enumerate([0,1,2,3]): m.add(harp(n[p]+12*(p>0),3.2,.5),t+k*q*.5+(.02*k),-.25+.12*k)
        for x in n[1:]: m.add(strings(x+12,4*q,.5,1.4,1.6,1200),t,P(x),1.2)
        m.add(bass(n[0],3*q,.32),t)
    for x,b,d in seq('F#5:2 E5:1 D5:1  B4:3 r:1  G4:1 B4:1 D5:1.5 E5:.5  E5:2 D5:2  F#5:1.5 E5:.5 D5:2  B4:2 A4:2  G4:1 A4:1 B4:2  C#5:3 r:1  B4:1 D5:1 G5:2  F#5:2 D5:2  E5:1 F#5:1 E5:1 D5:1  D5:4')[0]:
        m.add(clar(x,d*q*.95,.62),b*q,.1,1.3)
        if b>=32: m.add(celesta(x+12,2.6,.36),b*q,-.3,1.4)
    return m
def boat():
    """小船：6/8 摇船曲，G 大调，竖琴一摇一摆，长笛唱主旋律，低音提琴像桨"""
    e=60/50/3; U=lambda s:[nt(x)+0 for x in s.split()]; C2={'G':'G2 D3 G3 B3','C':'C3 G3 C4 E4','D':'D3 A3 D4 F#4','Em':'E2 B2 G3 E4','Am':'A2 E3 A3 C4','D7':'D3 A3 C4 F#4','Bm':'B2 F#3 B3 D4','Cm':'C3 G3 D#4 G4'}
    bars='G G C G Em Am D7 G  G Bm C G Am Em D7 G  C G Am Em C Cm G D7  G Bm C G Am D7 G G'.split(); m=Mix(len(bars)*6*e,.40,3.2); m.len=len(bars)*6*e
    for i,c in enumerate(bars):
        t=i*6*e; n=U(C2[c]); 
        for k,p in enumerate([0,2,3,1,3,2]): m.add(harp(n[p]+12*(p>0),2.2,.70 if k in(0,3) else .44),t+k*e+R.normal(0,.007),-.3+.1*k)
        m.add(bass(n[0],2.4*e,.62),t); m.add(bass(n[1],2.2*e,.40),t+3*e)
        for x in n[1:]: m.add(strings(x+12,6*e,.55,.9,1.2,1500),t,P(x),1.2)
    M1='D5:2 G5:1 B5:2 A5:1  G5:3 D5:3  E5:2 G5:1 C6:2 B5:1  B5:3 r:3  G5:2 F#5:1 E5:2 B4:1  C5:2 E5:1 A5:3  A5:2 G5:1 F#5:2 E5:1  G5:6'
    M2='D5:2 G5:1 B5:2 A5:1  F#5:3 D5:3  E5:2 G5:1 C6:2 B5:1  D5:3 G5:3  C5:2 E5:1 A5:2 G5:1  G5:2 E5:1 B4:3  A4:2 D5:1 F#5:2 A5:1  G5:6'
    M3='E5:3 G5:2 E5:1  D5:3 B4:3  C5:2 E5:1 A5:2 C6:1  B5:6  E5:2 G5:1 C6:2 G5:1  D#5:2 G5:1 C6:3  B5:2 A5:1 G5:2 D5:1  A5:6'
    for b0,mel,ins in((0,M1,'f'),(8,M2,'fc'),(16,M3,'s'),(24,M2,'fc')):
        for x,b,d in seq(mel)[0]:
            at=(b0*6+b)*e
            if 'f' in ins: m.add(flute(x,d*e*.95,.62),at,-.1,1.2)
            if 'c' in ins: m.add(celesta(x+12,2.2,.30),at,.35,1.4)
            if ins=='s': m.add(strings(x,d*e*.96,1.25,.22,.7,2600),at,-.25,1.2); m.add(celesta(x+12,2.4,.40),at,.3,1.4)
    return m
def maze():
    """迷宫：E 多利亚，单簧管踮着脚走，拨奏 + 钟表嘀嗒 + 偶尔一声钟琴"""
    q=60/104; bars='Em Em A Em Em C B7 Em  G D C B7 Em A B7 Em  C G A Em C B7 Em Em'.split(); C3=dict(CH,**{'D':'D3 A3 D4 F#4','G':'G2 D3 B3 G4'}); m=Mix(len(bars)*4*q,.22,1.8); m.len=len(bars)*4*q
    for i,c in enumerate(bars):
        t=i*4*q; n=[nt(x) for x in C3[c].split()]
        for k,(p,v) in enumerate([(0,.95),(2,.5),(1,.7),(3,.5)]): m.add(pizz(n[p]+(12 if p>1 else 0),.45,v),t+k*q,-.3+.15*k)
        for k in(1.5,3.5): m.add(pizz(n[2]+12,.3,.35),t+k*q,.35)
        for k in range(8): m.add(tick(.8 if k%2==0 else .5,k%2==0),t+k*.5*q,.55 if k%2 else -.55,.6)
        m.add(bass(n[0],q*.8,.45),t)
        if i%4==3: m.add(glock(n[3]+24,2.,.16),t+3*q,.6,1.8)
        if i>=16:
            for x in n[1:]: m.add(strings(x+12,4*q,.34,.8,.9,1300),t,P(x),1.1)
    K1='E4:.5 r:.5 G4:.5 A4:.5 B4:.5 r:.5 B4:.5 r:.5  D5:.5 C#5:.5 B4:.5 A4:.5 G4:1 r:1  C#5:.5 r:.5 C#5:.5 B4:.5 A4:.5 r:.5 E4:.5 r:.5  G4:.5 F#4:.5 E4:1 r:2  E4:.5 r:.5 G4:.5 A4:.5 B4:.5 r:.5 E5:.5 r:.5  D5:.5 C5:.5 B4:.5 G4:.5 E4:1 r:1  D#4:.5 r:.5 F#4:.5 A4:.5 C5:.5 B4:.5 A4:.5 F#4:.5  E4:1 r:3'
    K2='B4:.5 r:.5 D5:.5 r:.5 G5:.5 F#5:.5 E5:.5 D5:.5  F#5:.5 r:.5 D5:.5 r:.5 A4:1 r:1  E5:.5 r:.5 C5:.5 r:.5 G4:.5 A4:.5 B4:.5 C5:.5  B4:.5 A4:.5 F#4:.5 D#4:.5 B4:1 r:1  E4:.5 G4:.5 B4:.5 E5:.5 D5:.5 r:.5 B4:.5 r:.5  C#5:.5 r:.5 A4:.5 r:.5 E4:1 r:1  F#4:.5 A4:.5 C5:.5 B4:.5 A4:.5 F#4:.5 D#4:.5 F#4:.5  E4:1 r:3'
    for b0,mel,ins in((0,K1,0),(8,K2,0),(16,K1,1)):
        for x,b,d in seq(mel)[0]:
            at=(b0*4+b)*q; m.add(clar(x,d*q*.62,.80) if not ins else celesta(x+12,1.2,.55),at,.05 if not ins else .2,1. if not ins else 1.5)
            if ins: m.add(clar(x-12,d*q*.5,.42),at+q*.0,-.2,1.)
    return m
def tower():
    """点灯：主题在 4/4 里一层层加起来，钟琴像灯一盏盏亮"""
    q=60/92; bars='D D G G Bm7 Bm7 A7s A7  D A/C# Bm F#m G D/F# Em7 A7  G A Bm D/F# G Em7 A7s A7'.split(); m=Mix(len(bars)*4*q,.34,2.8); m.len=len(bars)*4*q
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c); L=i//8
        for k,p in enumerate([0,1,2,3,2,3,1,2]): m.add(harp(n[p]+12*(p>0),1.8,.60 if k%4==0 else .40),t+k*.5*q,-.35+.09*k)
        for x in n[1:]: m.add(strings(x+12,4*q,.45+.16*L,.7,1.0,1500+500*L),t,P(x),1.1)
        m.add(bass(n[0],3*q,.48),t); 
        if L: 
            for k in range(8): m.add(shaker(.4 if k%2 else .2),t+k*.5*q,.5,.5)
        if i%2==0: m.add(glock(n[2]+24,2.6,.22),t+2*q,.55,1.7); m.add(glock(n[3]+24,2.6,.16),t+3*q,-.55,1.7)
        if i%8==7: m.add(swell(2*q,.7),t+2*q,0,.8)
    X1='r:2 A4:1 D5:1  F#5:3 E5:1  r:2 B4:1 D5:1  G5:3 F#5:1  r:2 D5:1 F#5:1  A5:3 F#5:1  E5:2 D5:2  E5:4'
    X2='A4:1 D5:1 F#5:2  E5:3 D5:1  B4:1 D5:1 E5:2  A4:4  A4:1 D5:1 F#5:2  A5:3 F#5:1  E5:1.5 F#5:.5 E5:1 C#5:1  E5:4'
    X3='B5:2 A5:1 G5:1  A5:2 G5:1 E5:1  F#5:2 E5:1 D5:1  A5:4  B5:1 A5:1 G5:1 F#5:1  G5:2 E5:2  D5:2 E5:2  E5:4'
    for b0,mel,L in((0,X1,0),(8,X2,1),(16,X3,2)):
        for x,b,d in seq(mel)[0]:
            at=(b0*4+b)*q; m.add(celesta(x+12,2.4,.52),at,.22,1.4)
            if L>=1: m.add(flute(x,d*q*.94,.42),at,-.2,1.2)
            if L>=2: m.add(strings(x,d*q*.95,1.1,.25,.7,2800),at,-.3,1.1)
    return m
def finale():
    """星光路：主题完整唱一遍，弦乐、长笛、八音盒、定音鼓一起；最后慢慢静下来"""
    q=60/80; bars=HA+HA2+HB+HA2; m=Mix(len(bars)*3*q,.44,3.8); m.len=len(bars)*3*q
    for i,c in enumerate(bars):
        t=i*3*q; n=ch(c); L=min(2,i//8) if i<24 else 1.0
        for k,p in enumerate([0,1,2,3,2,1]): m.add(harp(n[p]+12*(p>0),2.4,.60 if k==0 else .44),t+k*.5*q+R.normal(0,.006),-.4+.13*k)
        for x in n: m.add(strings(x+12,3*q,.62+.18*L,.7,1.2,1700+500*L),t,P(x),1.2)
        m.add(bass(n[0],2.7*q,.55),t)
        if 8<=i<24 and i%4==0: m.add(timp(n[0] if n[0]>=38 else n[0]+12,2.4,.42),t,0,1.)
        if i in(7,15,23): m.add(swell(3*q,.9),t,0,.9)
        if i>=8: m.add(glock(n[3]+24,2.8,.15),t+2*q,.6,1.8)
    for b0,mel,k in((0,A1,0),(8,A2,1),(16,B1,2),(24,A2,0)):
        for x,b,d in seq(mel)[0]:
            at=(b0*3+b)*q; m.add(celesta(x+12,2.8,.60),at,.2,1.4)
            if k>=1: m.add(strings(x+0,d*q*.97,1.25,.28,.8,3000),at,-.25,1.2); m.add(flute(x+(12 if k==2 and x<78 else 0),d*q*.95,.40),at,.1,1.2)
    return m
def race():
    """限时挑战：小跑的拨奏 + 沙锤，调皮、明亮"""
    q=60/138; bars='D D G A D D Em7 A7  G A F#m Bm Em7 A7 D D'.split(); m=Mix(len(bars)*4*q,.18,1.5); m.len=len(bars)*4*q
    for i,c in enumerate(bars):
        t=i*4*q; n=ch(c)
        for k in range(4): m.add(pizz(n[0] if k%2==0 else n[1],.4,.95),t+k*q,-.2); m.add(pizz(n[2]+12,.3,.55),t+(k+.5)*q,.25); m.add(pizz(n[3]+12,.3,.5),t+(k+.5)*q,.35)
        for k in range(16): m.add(shaker(.85 if k%4==2 else .35,.06),t+k*.25*q,.5,.3)
        for k,v in((0,.7),(1.5,.5),(2.5,.6),(3,.5)): m.add(block(v*.6,1040 if v>.6 else 780),t+k*q,-.55,.6)
        m.add(bass(n[0],q*.8,.6),t); m.add(bass(n[0],q*.6,.45),t+2*q)
    for x,b,d in seq('D5:.5 F#5:.5 A5:1 F#5:.5 A5:.5 D6:1  C#6:.5 A5:.5 F#5:1 D5:1 r:1  B5:.5 A5:.5 G5:.5 F#5:.5 G5:.5 A5:.5 B5:1  A5:2 E5:1 r:1  D5:.5 F#5:.5 A5:1 F#5:.5 A5:.5 D6:1  E6:.5 D6:.5 A5:1 F#5:1 r:1  G5:.5 F#5:.5 E5:.5 G5:.5 B5:.5 A5:.5 G5:.5 F#5:.5  E5:2 A5:1 r:1  B5:1 G5:.5 B5:.5 D6:1 B5:1  C#6:1 A5:.5 C#6:.5 E6:1 C#6:1  A5:1 F#5:1 C#6:1 A5:1  B5:2 F#5:1 r:1  G5:.5 A5:.5 B5:1 E5:.5 F#5:.5 G5:1  A5:.5 G5:.5 F#5:.5 E5:.5 C#5:1 E5:1  D5:.5 F#5:.5 A5:.5 D6:.5 A5:1 F#5:1  D5:2 r:2')[0]:
        m.add(glock(x+12,1.2,.42),b*q,.15,1.1); m.add(clar(x,d*q*.6,.50),b*q,-.15,.9)
    return m
ALL=dict(night=(night,-24),rescue=(rescue,-23.5),sorry=(sorry,-25),boat=(boat,-23),maze=(maze,-24),tower=(tower,-23),finale=(finale,-21.5),race=(race,-22.5))
if __name__=='__main__':
    O=sys.argv[1]; os.makedirs(O,exist_ok=True); only=sys.argv[2].split(',') if len(sys.argv)>2 else ALL; J=json.load(open(O+'/music_len.json')) if os.path.exists(O+'/music_len.json') else {}
    for k in only:
        f,r=ALL[k]; m=f(); y=m.out(r); sf.write(f'{O}/{k}.wav',y.T.astype('f4'),SR,subtype='PCM_16'); J[k]=round(m.len,5); print(k,round(m.len,1),'秒 峰值',round(float(np.abs(y).max()),2),flush=True)
    json.dump(J,open(O+'/music_len.json','w'))
