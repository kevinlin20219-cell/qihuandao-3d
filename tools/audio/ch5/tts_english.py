"""带英文的句子：念慢一点、多试几次，要识别工具听得出英文词才算；没读清楚的中文句子也重录。"""
import sys,re,json,hashlib; sys.path.insert(0,'/home/claude/tts'); from tts_common import *; from scipy.signal import resample_poly
src=open('/home/claude/tts/tts_batch.py').read(); exec(src[src.index('def trim'):src.index("want=lambda")]); exec(src[src.index('def f0'):src.index("RF={")])
L=json.load(open(T+'lines.json')); J=json.load(open(T+'meta.json')); t=tts(2); RA=so.OfflineRecognizer.from_sense_voice(model=A+'model.int8.onnx',tokens=A+'tokens.txt',num_threads=2,language='auto',use_itn=False); r=asr(); sp=spk(); R16={}; RF={}
AGAIN=['我不会弹。北北会！','樱花路一直往前。','鼓一响，小兽就离开那棵树。','砰！它们翻了个身，差点醒了。等呼噜最响再踢！','可是球一响，它们就醒了。','呜——！我是最低的那根！','三只都响了！雾全散了！','派派说她想试试，让她来。','花瓣往那边聚了，走！','第二只！还有一只，听！']
EN=re.compile('[A-Za-z]+')
for l in L:
    k=l['character']+'|'+l['say']; en=[w.lower() for w in EN.findall(l['say'])]; ag=l['text'] in AGAIN and J[k]['cer']>0
    if not en and not ag: continue
    w=l['character']; 
    if w not in R16: R16[w]=sp(ref(w,16000)[0],16000); RF[w]=f0(ref(w,24000)[0],24000)
    say=l['say']; say=re.sub(r'(?<=[\u4e00-\u9fff])([A-Za-z]+)',r' \1',say); say=re.sub(r'([A-Za-z]+)(?=[\u4e00-\u9fff])',r'\1 ',say); best=None; zh=norm(re.sub('[A-Za-z]','',say)); nn=len(zh)+2.2*len(en)
    for i in range(12):
        a,sr=gen(t,w,say,8,(.80 if nn<6 else .88) if en else .95); a=trim(a,sr); d=len(a)/sr; b=resample_poly(a,2,3).astype(np.float32); h=hear(RA if en else r,b,16000); hz=re.sub('[A-Za-z]','',h); got=[x.lower() for x in EN.findall(h)]; miss=sum(all(e[:4]!=g[:4] for g in got) for e in set(en)); c=cer(zh,hz) if len(norm(hz)) else 1.; s=float(sp(b,16000)@R16[w]); cps=nn/max(.1,d); pf=f0(a,sr); pd=abs(np.log(pf/RF[w])) if pf else .1; sc=miss*2+c*3+max(0,.62-s)*2+max(0,pd-.24)+(cps>6.2)*.5+(cps<1.7)*.5
        if best is None or sc<best[0]: best=(sc,a,sr,c,s,d,h,i,miss,cps)
        if sc<.08: break
    sc,a,sr,c,s,d,h,i,miss,cps=best; f='x'+hashlib.md5(k.encode()).hexdigest()[:11]+'.wav'; sf.write(T+'out/'+f,a,sr); J[k]=dict(file=f,cer=round(c,3),sim=round(s,3),dur=round(d,2),heard=h,tries=i+1,cps=round(cps,1),en=miss); print(l['text'],'|',h,'| 漏英文',miss,'错字率',round(c,2),'音色',round(s,2),'秒',round(d,2),'试',i+1,flush=True)
    json.dump(J,open(T+'meta.json','w'),ensure_ascii=False,indent=0)
