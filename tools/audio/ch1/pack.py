"""把曲子转成游戏用的 mp3，写 index.json（第一、二章共用）。用法：python3 pack.py 曲子目录 ../../../site/audio/ch1
末尾的余音留着，长度写进索引，程序让下一遍在余音里接上。每章合计不超过 4 MB。"""
import sys,os,json,subprocess
md,O=sys.argv[1:3]; os.makedirs(O,exist_ok=True); L=json.load(open(md+'/music_len.json')); M={}
for k,n in L.items():
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{md}/{k}.wav','-c:a','libmp3lame','-b:a','80k','-ac','2','-ar','44100','-map_metadata','-1',f'{O}/{k}.mp3'],check=True); M[k]={'file':k+'.mp3','len':n}
json.dump({'music':M},open(O+'/index.json','w'),ensure_ascii=False,separators=(',',':')); s=sum(os.path.getsize(f'{O}/{k}.mp3') for k in M)/1e6; print(len(M),'首',round(sum(L.values())),'秒',round(s,2),'MB'); assert s<4
