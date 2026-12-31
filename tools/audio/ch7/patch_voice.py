"""把修好的几句放进 voice_ch7_v001 的一个新小包，索引指过去；旧包不动。用法：python3 patch_voice.py 编号=wav …"""
import sys; IDS=[a.split('=') for a in sys.argv[1:]]; sys.argv=['x','']; from tone_pick import *
def act(a,sr):
    w=int(.02*sr); n=len(a)//w; e=np.sqrt((a[:n*w].reshape(n,w)**2).mean(1)); k=e>e.max()*.12; return float(np.sqrt((e[k]**2).mean()))
by={l[4]:(k,l) for k,l in D['lines'].items()}; buf=bytearray(); no=len(D['packs']); done=[]
for id,p in IDS:
    k,l=by[id]; open('/tmp/x.mp3','wb').write(open(V+D['packs'][l[0]],'rb').read()[l[1]:l[1]+l[2]]); old=rd('/tmp/x.mp3',24000); a,sr=sf.read(p); a=np.asarray(a,np.float32); a=a-a.mean(); a=a*act(old,24000)/act(a,sr)   # 和原来那句一样响
    if np.abs(a).max()>.89: a=np.where(np.abs(a)>.6,np.sign(a)*(.6+.29*np.tanh((np.abs(a)-.6)/.29)),a)
    f=int(.006*sr); a[:f]*=np.linspace(0,1,f); a[-f*2:]*=np.linspace(1,0,f*2); a=np.concatenate([np.zeros(int(.025*sr)),a,np.zeros(int(.1*sr))]); sf.write('/tmp/y.wav',a,sr); subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/y.wav','-ac','1','-ar','24000','-c:a','libmp3lame','-b:a','64k','/tmp/y.mp3'],check=True); b=open('/tmp/y.mp3','rb').read()
    D['lines'][k]=[no,len(buf),len(b),round(len(a)/sr,2),id]; buf+=b; done.append((id,l[3],round(len(a)/sr,2)))
D['packs'].append(f'voice_{no}.wasm'); open(V+f'voice_{no}.wasm','wb').write(buf); json.dump(D,open(V+'voice_index.json','w',encoding='utf-8'),ensure_ascii=False); print(done,len(buf))
