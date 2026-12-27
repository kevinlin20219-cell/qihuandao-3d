"""把合成好的逐句配音整理成交付目录：首尾静音、音量统一（和前两章已有的配音一样响）、转 mp3、写 voice_manifest.json。
用法：python3 finish_voice.py <lines.json> <meta.json> <wav 目录> <参考配音目录(site/voice/voice_v005)> <输出目录>；再用 tools/pack_voice.py 打包。"""
import json,sys,os,subprocess,random
import numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
LJ,MJ,W,V,O=sys.argv[1:6]; os.makedirs(O,exist_ok=True); L=json.load(open(LJ)); J=json.load(open(MJ))
def act(a,sr):
    w=int(.02*sr); n=len(a)//w; e=np.sqrt((a[:n*w].reshape(n,w)**2).mean(1)); k=e>e.max()*.12; return float(np.sqrt((e[k]**2).mean()))
idx=json.load(open(V+'/voice_index.json')); random.seed(3); ref=[]
for k,l in random.sample(sorted(idx['lines'].items()),40):
    b=open(f"{V}/{idx['packs'][l[0]]}",'rb').read()[l[1]:l[1]+l[2]]; r=subprocess.run(['ffmpeg','-v','error','-i','-','-ac','1','-ar','24000','-f','f32le','-'],input=b,capture_output=True); ref.append(act(np.frombuffer(r.stdout,np.float32),24000))
T=float(np.median(ref)); print('参考响度',round(20*np.log10(T),1),'dB，范围',round(20*np.log10(min(ref)),1),round(20*np.log10(max(ref)),1))
def one(l):
    m=J[l['character']+'|'+l['say']]; a,sr=sf.read(W+'/'+m['file']); a=a-a.mean(); g=T/act(a,sr)*(1.35 if '太坏了' in l['say'] else 1); a=a*g   # 口头禅念得最响（用户定的）
    pk=np.abs(a).max()
    if pk>.89: a=np.where(np.abs(a)>.6,np.sign(a)*(.6+.29*np.tanh((np.abs(a)-.6)/.29)),a)   # 只压最高的尖
    f=int(.006*sr); a[:f]*=np.linspace(0,1,f); a[-f*2:]*=np.linspace(1,0,f*2); a=np.concatenate([np.zeros(int(.025*sr)),a,np.zeros(int(.10*sr))]); t=f"{O}/{l['id']}.wav"; sf.write(t,a,sr); subprocess.run(['ffmpeg','-v','error','-y','-i',t,'-ac','1','-ar','24000','-c:a','libmp3lame','-b:a','64k',f"{O}/{l['id']}.mp3"],check=True); os.remove(t)
    return dict(id=l['id'],character=l['character'],text=l['text'],file=l['id']+'.mp3',duration_seconds=round(len(a)/sr,2),spoken=l['say'])
miss=[l for l in L if l['character']+'|'+l['say'] not in J]; print('还没合成',len(miss)); L=[l for l in L if l not in miss]
with ThreadPoolExecutor(2) as ex: items=list(ex.map(one,L))
json.dump(dict(batch='voice_ch7_v001',items=items),open(O+'/voice_manifest.json','w'),ensure_ascii=False,indent=0); print(len(items),'句',round(sum(i['duration_seconds'] for i in items)/60,1),'分钟')
