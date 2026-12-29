"""主界面的循环曲（60 秒，全部算式合成）：开场动画的主题放慢，钢琴 → 长笛和弦乐 → 合起来 → 竖琴带回开头。python3 menu_music.py → site/film/menu.mp3
首尾各多放 0.2 秒（内容就是循环的另一头），播放时在 0.2 秒和 0.2+L 秒之间循环，mp3 的空白不会造成断口"""
import re,os,sys,subprocess; from synth_base import *; import soundfile as sf
G=os.path.dirname(os.path.abspath(__file__)); src=open(G+'/score.py',encoding='utf8').read(); i=src.index('N={n:i'); exec(src[i:src.index('def spic(')]) # 音名、和弦、钢琴、人声、圆号和片子共用
q=60/72.; BARS=18; L=BARS*4*q; TAIL=6.; M=Mix(L+TAIL,.36,3.2); A=lambda x,b,p=0.,s=1.2:M.add(x,b*q+R.normal(0,.006)+.02,p,s); P=lambda i,a=.5:a*np.sin(i*2.39)
def pad(c,b,d,v,cut=1500,at=.9): [A(strings(x+12,d*q,v,at,1.3,cut),b,P(x),1.3) for x in ch(c)[1:]]; A(strings(ch(c)[0],d*q,v*1.25,at,1.2,600),b,0,.6)
def arp(c,b,n,v,up=12): a=ch(c); o=[a[0]+up,a[1]+up,a[2]+up,a[3]+up,a[1]+up+12,a[3]+up,a[2]+up,a[1]+up]; [A(harp(o[k%8],2.6,v*(1. if k%4==0 else .78)),b+k*.5,-.45+.12*(k%8),1.5) for k in range(n)]
def left(c,b,v): a=ch(c); [A(piano(x,3.6,v*(1 if k==0 else .7)),b+[0,1,2,3][k],-.2,1.2) for k,x in enumerate((a[0],a[1],a[3],a[2]))]
# 每小节的和弦（半小节一换的写两个）
CD=[('C',),('F',),('Dm7','G'),('C',),('Am',),('Fmaj',),('Dm7','G'),('C/E',),('Fadd',),('Em',),('Am7',),('Gsus','G'),('C',),('F',),('Dm7','G'),('Cadd',),('Fadd',),('Gsus',)]
TH=[('C5',0,1),('G4',1,1),('E5',2,1.5),('G5',3.5,.5),('A5',4,2),('G5',6,1),('E5',7,1),('F5',8,1),('E5',9,1),('D5',10,1),('B4',11,1),('C5',12,3.5)]
T2=[('C5',0,1),('G4',1,1),('E5',2,1.5),('G5',3.5,.5),('A5',4,1.5),('C6',5.5,.5),('G5',6,2),('F5',8,1.5),('E5',9.5,.5),('D5',10,1),('G5',11,1),('E5',12,3.5)]
B_=[('A5',0,1.5),('G5',1.5,.5),('E5',2,2),('G5',4,1.5),('E5',5.5,.5),('B4',6,2),('C5',8,1),('D5',9,1),('E5',10,1),('A5',11,1),('G5',12,3),('D5',15,1)]
for b,cs in enumerate(CD):
    d=4/len(cs); S=0 if b<4 else 1 if b<8 else 2 if b<12 else 3 if b<16 else 4
    for h,c in enumerate(cs):
        t=b*4+h*d; pad(c,t,d,[.13,.26,.32,.42,.24][S],[1000,1500,1700,2200,1300][S],[1.2,.9,.8,.6,1.][S]); S in(1,2,3) and [A(hum(x+12,d*q,.16 if S<3 else .24,5,.6,.9,1700),t,P(x,.7),1.8) for x in ch(c)[2:]]
        if S in(0,): len(cs)==1 and left(c,t,.30) or len(cs)==2 and [A(piano(x,2.8,.26),t+k,-.2,1.2) for k,x in enumerate((ch(c)[0],ch(c)[2]))]
        else: arp(c,t,int(d*2),[0,.30,.34,.38,.34][S]); S==3 and A(bass(ch(c)[0],d*q*.95,.30),t,0,.4)
for x,b,d in TH: A(piano(nt(x),3.6,.62),b,.05,1.5); A(celesta(nt(x)+12,2.6,.10),b,.3,2.2)
for x,b,d in T2: A(lp(flute(nt(x),d*q*.98,.52),2600),16+b,-.15,1.6); A(piano(nt(x),3.,.26),16+b,.1,1.4)
for x,b,d in B_: A(strings(nt(x),d*q*.98,.52,.18,.5,2300),32+b,.2,1.4); A(piano(nt(x),3.2,.34),32+b,.05,1.4)
for x,b,d in TH: A(strings(nt(x),d*q*.98,.62,.12,.45,2800),48+b,.15,1.3); A(lp(flute(nt(x)+12,d*q*.98,.24),3200),48+b,-.25,1.6); A(horn(nt(x)-12,d*q*.95,.30),48+b,-.3,1.4); A(piano(nt(x),3.2,.44),48+b,.05,1.4)
for k,(x,b) in enumerate((('G6',14.5),('C7',15),('E6',30.5),('G6',31),('D7',47),('C7',62.),('G6',63.))): A(glock(nt(x),2.8,.12),b,P(k,.6),2.6)
for x,b in(('A5',64),('C6',65),('G5',66),('E5',67),('D5',68),('G5',69),('D6',70)): A(celesta(nt(x),3.,.30),b,.15,2.2); A(piano(nt(x)-12,3.,.24),b,-.1,1.4)
h=ir(M.room); h/=np.sqrt((h**2).sum(1,keepdims=True)); y=M.d+M.wet*np.stack([fftconvolve(M.w[c],h[c])[:M.n] for c in(0,1)]); n=int(round(L*SR)); o=y[:,:n].copy(); t_=y[:,n:]; o[:,:t_.shape[1]]+=t_ # 尾巴接回开头
W3=np.concatenate([o,o,o],1); W3=np.stack([lp(hp(c,40),6500,1) for c in W3]); g=np.sqrt((W3**2).mean()); W3*=.085/g; W3=np.tanh(W3*1.1)/1.1; e=int(.2*SR); z=W3[:,n-e:2*n+e]
out=sys.argv[1] if len(sys.argv)>1 else '/tmp/menu.wav'; sf.write(out,z.T,SR); mp=G+'/../../site/film/menu.mp3'; subprocess.run(['ffmpeg','-y','-loglevel','error','-i',out,'-c:a','libmp3lame','-b:a','112k',mp]); print('L=%.4f 峰 %.2f'%(L,np.abs(z).max()),os.path.getsize(mp)//1024,'KB')
for a in range(0,int(L),6): s=z[:,int((a+.2)*SR):int((a+6.2)*SR)]; print(a,'%.1f dB'%(20*np.log10(np.sqrt((s**2).mean()))),'刺耳 %.1f'%(10*np.log10((np.stack([bp(c,2000,6500) for c in s])**2).mean()/(np.stack([bp(c,150,1500) for c in s])**2).mean())))
