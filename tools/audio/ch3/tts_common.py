import json,os,subprocess,numpy as np,soundfile as sf,sherpa_onnx as so
T='/home/claude/tts/'; Z=T+'sherpa-onnx-zipvoice-distill-int8-zh-en-emilia/'; G='/home/claude/qihuandao-3d/'
U='/mnt/user-data/uploads/奇幻岛2D五章探险_20261015/game/art/dialogue/'
def line(vid):
    j=json.load(open(G+'site/voice/voice_v005/voice_index.json'))
    for k,v in j['lines'].items():
        if v[4]==vid: b=open(os.path.join(G+'site/voice/voice_v005',j['packs'][v[0]]),'rb').read()[v[1]:v[1]+v[2]]; return b
REF={'tangtuan':('ch1_141','它一直甩头，靠不近……派派能让它安静下来。'),'hanhan':('ch1_002','派派，用你的放大镜看看北边的藤蔓。'),'paipai':('ch1_201','藤蔓好密……派派眼睛最尖，让她看看。'),'youyou':('ch2_cl_102','地图上的旧船屋在西岸上游。浮木两岸都有。'),'beibei':('ch2_cl_096','踩着露出来的石头，走到这一段的尽头。'),
 'oudi':(U+'chapter_19.wav','湖边的开关在树上。小助手，到你啦！我们先找一条能飞过去的路线。'),'jiaxun':(U+'chapter_01.wav','平台绕开障碍，把材料送到码头了。先检查连接扣，再试船。'),'jiashuo':(U+'chapter_12.wav','我看见卡住的小塞块了！连接扣松开，船可以试水啦。')}
def rd(p,sr): 
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True); return np.frombuffer(r.stdout,np.float32).copy()
def ref(who,sr=24000):
    s,t=REF[who]; p=T+f'ref_{who}.wav'
    if not os.path.exists(p):
        if not s.startswith('/'): open('/tmp/_r.mp3','wb').write(line(s)); s='/tmp/_r.mp3'
        a=rd(s,24000); a=a/max(1e-6,np.abs(a).max())*.8; sf.write(p,a,24000)
    return rd(p,sr),t
def tts(threads=2):
    c=so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(zipvoice=so.OfflineTtsZipvoiceModelConfig(tokens=Z+'tokens.txt',encoder=Z+'encoder.int8.onnx',decoder=Z+'decoder.int8.onnx',data_dir=Z+'espeak-ng-data',lexicon=Z+'lexicon.txt',vocoder=T+'vocos_24khz.onnx',feat_scale=.1,t_shift=.5,target_rms=.1,guidance_scale=1.0),num_threads=threads,provider='cpu')); assert c.validate(); return so.OfflineTts(c)
def gen(t,who,text,steps=8,speed=1.0,refx=None):
    a,rt=refx or ref(who); g=so.GenerationConfig(); g.reference_audio=a; g.reference_sample_rate=24000; g.reference_text=rt; g.num_steps=steps; g.speed=speed
    r=t.generate(text,g); return np.array(r.samples,np.float32),r.sample_rate
A=T+'sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2025-09-09/'
def asr(): return so.OfflineRecognizer.from_sense_voice(model=A+'model.int8.onnx',tokens=A+'tokens.txt',num_threads=2,language='zh',use_itn=False)
def hear(r,a,sr):
    s=r.create_stream(); s.accept_waveform(sr,a); r.decode_stream(s); return s.result.text
def spk():
    e=so.SpeakerEmbeddingExtractor(so.SpeakerEmbeddingExtractorConfig(model=T+'3dspeaker_speech_eres2net_base_sv_zh-cn_3dspeaker_16k.onnx',num_threads=2)); 
    def f(a,sr): s=e.create_stream(); s.accept_waveform(sr,a); s.input_finished(); v=np.array(e.compute(s)); return v/np.linalg.norm(v)
    return f
import re
from pypinyin import lazy_pinyin
def norm(t): return re.sub(r'[^\u4e00-\u9fffA-Za-z0-9]','',t)
def cer(a,b):
    a,b=lazy_pinyin(norm(a)),lazy_pinyin(norm(b)); f=lambda s:re.sub(r'^(zh|ch|sh)',lambda m:m[0][0],s).replace('ng','n'); a=[f(x) for x in a]; b=[f(x) for x in b]
    d=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        p=d[:]; d[0]=i
        for j,y in enumerate(b,1): d[j]=min(p[j]+1,d[j-1]+1,p[j-1]+(x!=y))
    return d[-1]/max(1,len(a))
