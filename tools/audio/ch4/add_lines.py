"""往已经打好的配音包末尾补几句，前面的一个字节都不动。用法：python3 add_lines.py 角色 台词 音频.wav [响度加几 dB] （可重复四个一组）"""
import sys,os,json,re,subprocess,numpy as np,soundfile as sf
V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../site/voice/voice_ch4_v001'); J=json.load(open(V+'/voice_index.json'))
norm=lambda t:re.sub(r"[\s，。、；：！？…—,.;:!?“”\"'（）()《》「」·~～]","",re.sub(r"[（(][^）)]*[）)]","",t))
def rd(b): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','-','-ac','1','-ar','24000','-f','f32le','-'],input=b,capture_output=True).stdout,np.float32)
def act(a,sr=24000): w=int(.02*sr); n=len(a)//w; e=np.sqrt((a[:n*w].reshape(n,w)**2).mean(1)); k=e>e.max()*.12; return float(np.sqrt((e[k]**2).mean()))
P=[open(f'{V}/{p}','rb').read() for p in J['packs']]; T=float(np.median([act(rd(P[l[0]][l[1]:l[1]+l[2]])) for l in list(J['lines'].values())[::13]])); A=sys.argv[1:]; last=len(P)-1; cur=bytearray(P[last]); n=len(J['lines'])
for i in range(0,len(A),4):
  who,text,wav,db=A[i:i+4]; k=f'{who}|{norm(text)}'; assert k not in J['lines'],k
  a,sr=sf.read(wav); assert sr==24000; a=a-a.mean(); a=a*T/act(a)*10**(float(db)/20); pk=np.abs(a); a=np.where(pk>.6,np.sign(a)*(.6+.29*np.tanh((pk-.6)/.29)),a); f=int(.006*sr); a[:f]*=np.linspace(0,1,f); a[-f*2:]*=np.linspace(1,0,f*2); a=np.concatenate([np.zeros(int(.025*sr)),a,np.zeros(int(.10*sr))])
  sf.write('/tmp/_l.wav',a,sr); b=subprocess.run(['ffmpeg','-v','error','-i','/tmp/_l.wav','-ac','1','-ar','24000','-c:a','libmp3lame','-b:a','64k','-f','mp3','-'],capture_output=True).stdout; n+=1
  J['lines'][k]=[last,len(cur),len(b),round(len(a)/sr,2),f'ch4_{n:03d}']; cur+=b; print(k,J['lines'][k])
open(f"{V}/{J['packs'][last]}",'wb').write(cur); json.dump(J,open(V+'/voice_index.json','w',encoding='utf-8'),ensure_ascii=False)
