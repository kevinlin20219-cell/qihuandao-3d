"""把合成好的音效、曲子、喊声打成游戏用的文件。用法：python3 pack.py <音效目录> <曲子目录> <喊声目录> <site/audio/ch4>
音效拼成一个 Int16 PCM 大包（sfx.wasm）+ index.json；曲子转 mp3（末尾的余音留着，长度写进索引，程序让下一遍在余音里接上）。"""
import sys, os, json, glob, subprocess
import numpy as np, soundfile as sf
sd,md,vd,O=sys.argv[1:5]; os.makedirs(O,exist_ok=True); RATE=24000; idx={}; buf=[]; at=0
for f in sorted(glob.glob(sd+'/*.wav'))+sorted(glob.glob(vd+'/v_*.wav')):
    x,r=sf.read(f,dtype='int16'); assert r==RATE and x.ndim==1,(f,r); idx[os.path.basename(f)[:-4]]=[at,len(x)]; buf.append(x); at+=len(x)
open(O+'/sfx.wasm','wb').write(np.concatenate(buf).astype('<i2').tobytes()); L=json.load(open(md+'/music_len.json')); M={}
for k,n in L.items():
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{md}/{k}.wav','-c:a','libmp3lame','-b:a','80k','-ac','2','-ar','44100',f'{O}/{k}.mp3'],check=True); M[k]={'file':k+'.mp3','len':n}
json.dump({'sfx':idx,'rate':RATE,'music':M},open(O+'/index.json','w'),ensure_ascii=False,separators=(',',':')); assert len(M)==8,M.keys(); print(len(idx),'个音效',round(at*2/1e6,2),'MB；曲子',round(sum(os.path.getsize(f'{O}/{k}.mp3') for k in M)/1e6,2),'MB')
