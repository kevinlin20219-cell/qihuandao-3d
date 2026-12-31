"""给第七章加新句子：接在最后一个包的后面，旧句子的位置不变。用法：python3 add_voice.py 编号 角色 台词 wav [编号 角色 台词 wav …]（在 /home/claude/tts 里跑）"""
import sys,re; A_=sys.argv[1:]; sys.argv=['x','']; from tone_pick import *
norm7=lambda t: re.sub(r"[\s，。、；：！？…—,.;:!?“”\"'（）()《》「」·~～]","",t)
def act(a,sr):
    w=int(.02*sr); n=len(a)//w; e=np.sqrt((a[:n*w].reshape(n,w)**2).mean(1)); k=e>e.max()*.12; return float(np.sqrt((e[k]**2).mean()))
P_=V+D['packs'][-1]; buf=bytearray(open(P_,'rb').read())
for i in range(0,len(A_),4):
    id,w,t,p=A_[i:i+4]; lv=[]
    for k,l in [q for q in D['lines'].items() if q[0].startswith(w+'|')][:12]:
        open('/tmp/x.mp3','wb').write(open(V+D['packs'][l[0]],'rb').read()[l[1]:l[1]+l[2]]); lv.append(act(rd('/tmp/x.mp3',24000),24000))   # 和这个人别的句子一样响
    a,sr=sf.read(p); a=np.asarray(a,np.float32); a=a-a.mean(); a=a*float(np.median(lv))/act(a,sr)
    if np.abs(a).max()>.89: a=np.where(np.abs(a)>.6,np.sign(a)*(.6+.29*np.tanh((np.abs(a)-.6)/.29)),a)
    f=int(.006*sr); a[:f]*=np.linspace(0,1,f); a[-f*2:]*=np.linspace(1,0,f*2); a=np.concatenate([np.zeros(int(.025*sr)),a,np.zeros(int(.1*sr))]); sf.write('/tmp/y.wav',a,sr); subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/y.wav','-ac','1','-ar','24000','-c:a','libmp3lame','-b:a','64k','/tmp/y.mp3'],check=True); b=open('/tmp/y.mp3','rb').read()
    k=w+'|'+norm7(t); assert k not in D['lines'],k; D['lines'][k]=[len(D['packs'])-1,len(buf),len(b),round(len(a)/sr,2),id]; buf+=b; print(k,round(len(a)/sr,2))
open(P_,'wb').write(buf); json.dump(D,open(V+'voice_index.json','w',encoding='utf-8'),ensure_ascii=False)
