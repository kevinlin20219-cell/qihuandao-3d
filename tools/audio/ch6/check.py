"""听不到声音时的客观检查：每小节拍数对不对、长音有没有和和弦撞半音、频谱偏闷还是偏刺、开头结尾和循环接口的响度、有没有爆音。用法：python3 check.py 曲子目录"""
import re,sys,json,ast,numpy as np,soundfile as sf,music as M
s=open('music.py',encoding='utf-8').read(); bad=0
for i,l in enumerate(s.split('\n'),1):
    for t in re.findall(r"'([^']*:[\d.]+[^']*\|[^']*)'",l):
        L=[sum(float(w.split(':')[1]) for w in b.split()) for b in t.split('|') if b.strip()]
        if len(set(np.round(L,3)))>1: print('行',i,'小节拍数不齐',L); bad+=1
print('拍数不齐的旋律：',bad)
calls=[]; real=M.mel
def spy(m,txt,b0,q,f,beats=4): calls.append((txt,b0,beats)); return None
M.mel=spy; M.Mix.add=lambda *a,**k:None; src={k:v[0] for k,v in M.ALL.items()}; NM=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
def bars_of(fn):   # 从函数里把和弦表抓出来
    import inspect; loc={}; code=inspect.getsource(fn); e=dict(M.__dict__)
    for m in re.finditer(r"^\s{4}(.*?;?\s*bars=.*?);\s*m=mk",code,re.M):
        for st in m[1].split(';'): exec(st.strip(),e)
    return e['bars']
for k,fn in src.items():
    calls.clear(); fn(); B=bars_of(fn); C=[]
    for txt,b0,bt in calls:
        for x,b,d in M.seq(txt)[0]:
            i=b0+int(b//bt); 
            if i>=len(B) or d<1: continue
            c=[y%12 for y in M.ch(B[i])]; iv=min((x-y)%12 for y in c); cl=[y for y in c if (x-y)%12 in(1,11)]
            if cl and x%12 not in c and d>=1.5: C.append(f'{NM[x%12]}({d:g}拍)对{B[i]}@{i}')
    print(k,len(B),'小节，长音撞半音：',sorted(set(C)) or '没有')
d=sys.argv[1]
for k in src:
    y,sr=sf.read(f'{d}/{k}.wav'); m=y.mean(1); n=json.load(open(d+'/music_len.json'))[k]; P=np.abs(np.fft.rfft(m[:int(n*sr)]))**2; f=np.fft.rfftfreq(int(n*sr),1/sr); b=[P[(f>=a)&(f<z)].sum()/P.sum() for a,z in((30,150),(150,500),(500,2000),(2000,6000),(6000,20000))]
    w=int(sr*2); r=[20*np.log10(np.sqrt((m[i:i+w]**2).mean())+1e-9) for i in range(0,int(n*sr)-w,w)]; e=20*np.log10(np.sqrt((m[int(n*sr):int((n+1)*sr)]**2).mean())+1e-9); dj=np.abs(np.diff(m)).max()
    print(f'{k:7s} 低 {b[0]:.2f} 中低 {b[1]:.2f} 中 {b[2]:.2f} 高 {b[3]:.3f} 极高 {b[4]:.4f}｜响度 {np.mean(r):.1f}（{min(r):.1f} 到 {max(r):.1f}）头 {r[0]:.1f} 尾 {r[-1]:.1f} 余音 {e:.1f}｜最大跳变 {dj:.2f}')
