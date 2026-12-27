#!/usr/bin/env python3
"""「第一二章加内容」的私有试玩页：只带第一章（加参数 ch2 就两章都带）用得到的文件。带「跳段」按钮。
VITE_TRIAL=1 tools/cloud/mk.sh /tmp/bx && python3 tools/cloud/pub12.py /tmp/bx /tmp/pubx && python3 tools/cloud/pack4.py /tmp/pubx /tmp/pubxp   → 按 /tmp/pubxp.json 分批上传"""
import sys,os,re,shutil,json
S,O=sys.argv[1:3]; TWO='ch2' in sys.argv[3:]; shutil.rmtree(O,ignore_errors=True); os.makedirs(O); R=os.path.dirname(os.path.abspath(__file__))+'/../envart/ch1/pub1_files.txt'
drop=r'ch[34]' if TWO else r'ch[234]'; who=['tangtuan','hanhan','paipai']+(['youyou','beibei'] if TWO else [])
KEEP=['assets','audio/intro','audio/ch1','basis']+(['audio/ch2','models/ch2_art_c12'] if TWO else [])+['voice/'+d for d in os.listdir(S+'/voice') if not re.search(drop,d)]+['models/'+x for x in 'life_v1 grip_v001 ch1_env env_common hero_v1'.split()]+open(R).read().split(); F=set()
KEEP+=[f'models/v2/{f}' for f in os.listdir(S+'/models/v2') if f.split('.')[0].split('_')[0] in who]
for k in KEEP:
    if os.path.isdir(f'{S}/{k}'): F|={os.path.relpath(os.path.join(r,f),S) for r,_,fs in os.walk(f'{S}/{k}',followlinks=True) for f in fs}
    elif os.path.exists(f'{S}/{k}'): F.add(k)
    else: print('没有',k)
for k in {f for f in F if not re.match(r'assets/viewer-',f)}: os.makedirs(os.path.dirname(f'{O}/{k}'),exist_ok=True); shutil.copy(f'{S}/{k}',f'{O}/{k}')
if not TWO: # 配音索引里去掉后面几章的包，免得去下载不存在的文件
    v=O+'/voice/voice_v005/voice_index.json'; q=json.load(open(v,encoding='utf-8')); n=next(i for i,x in enumerate(q['packs']) if 'ch2' in x); assert not any('ch1' in x for x in q['packs'][n:]); q['packs']=q['packs'][:n]; q['lines']={a:b for a,b in q['lines'].items() if b[0]<n}; json.dump(q,open(v,'w',encoding='utf-8'),ensure_ascii=False)
h=open(S+'/index.html',encoding='utf-8').read(); m=re.search(r'window\.__DEFAULT_MODELS=(\{.*?\});</script>',h,re.S); d=json.loads(m.group(1))
for k in ['ch3art','ch4art','oudi','jiaxun','jiashuo']+([] if TWO else ['ch2art','youyou','beibei']): d.pop(k,None)
h=h[:m.start(1)]+json.dumps(d,ensure_ascii=False)+h[m.end(1):]; T='奇幻岛 第一二章加内容试玩' if TWO else '奇幻岛 第一章加内容试玩'
h=re.sub(r'<title>.*?</title>',f'<title>{T}</title>\n<meta name="claude:search" content="奇幻岛 3D 儿童冒险游戏第一章的私有试玩页，用来试新加的玩法：绞盘里的松果、垫什么最省力的小实验、三个人的滚木接力、苔鹿身后的笔记石，还有望远镜、鸟窝、松鼠和花田四处探索。可以从头玩，也可以点跳段直接到某一段。">',h,count=1,flags=re.S)
if not TWO: i=h.rindex('</body>'); h=h[:i]+'<style>#startCh2,#startCh3,#startCh4{display:none!important}</style>\n'+h[i:]
open(O+'/index.html','w',encoding='utf-8').write(h); print(len(F),'个文件',round(sum(os.path.getsize(os.path.join(r,f)) for r,_,fs in os.walk(O) for f in fs)/1e6,1),'MB')
