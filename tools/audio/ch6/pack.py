"""把第六章的曲子打成游戏用的文件。用法：python3 pack.py <曲子目录> <site/audio/ch6>
每首量一遍响度，按和前几章差不多的响度调好，再转 mp3（末尾的余音留着，长度写进索引，程序让下一遍在余音里接上）。
雪暴、石巨人、雪橇的低音太多，笔记本小喇叭放不出来，先压一压低音，中音就出来了。"""
import sys, os, json, re, subprocess
md,O=sys.argv[1:3]; os.makedirs(O,exist_ok=True); L=json.load(open(md+'/music_len.json')); M={}
WANT=dict(camp=-21,think=-22.5,ice=-23,wind=-21.5,towers=-20.5,storm=-20.5,sled=-20,giant=-23,finale=-19); EQ=dict(storm='bass=g=-6:f=130:w=0.6,treble=g=3:f=2500:w=0.6',giant='bass=g=-5:f=130:w=0.6,treble=g=4:f=1500:w=0.6',sled='bass=g=-3:f=120:w=0.6')
def lufs(f,af): r=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af',af+'ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1])
for k,w in WANT.items():
    f=f'{md}/{k}.wav'; e=EQ[k]+',' if k in EQ else ''; g=w-lufs(f,e)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-af',f'{e}volume={g:.2f}dB,alimiter=limit=0.8:level=false','-c:a','libmp3lame','-b:a','80k','-ac','2','-ar','44100',f'{O}/{k}.mp3'],check=True); M[k]={'file':k+'.mp3','len':L[k]}; print(k,f'{g:+.1f} dB',round(L[k],1),'秒')
json.dump({'music':M},open(O+'/index.json','w'),ensure_ascii=False,separators=(',',':')); print('曲子',round(sum(os.path.getsize(f'{O}/{k}.mp3') for k in M)/1e6,2),'MB')
