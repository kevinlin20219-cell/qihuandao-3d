#!/bin/bash
# 第三章私有试玩页：只带第三章要用的模型，点「开始」直接进第三章。产物在 /tmp/ch3site（约 45 MB）
cd /home/claude/qihuandao-3d && python3 tools/cloud/lint_comment.py && VITE_CH3=1 bash tools/cloud/mk.sh /tmp/ch3full >/dev/null && rm -rf /tmp/ch3site && mkdir -p /tmp/ch3site/models && cd /tmp/ch3full && cp -rL assets audio basis /tmp/ch3site/ && cp -rL models/{tangtuan_i1,hanhan_i1,paipai_t2,magnifier_k1,youyou_c12,beibei_c13,oudi_d1,jiaxun_d1,jiashuo_d1}.wasm models/life_v1 models/grip_v001 models/env_common models/ch3_env /tmp/ch3site/models/ && mkdir -p /tmp/ch3site/voice && cp -rL voice/voice_ch3_v001 /tmp/ch3site/voice/ && rm -f /tmp/ch3site/assets/viewer-*.js
python3 - <<'E'
import re,json
s=open('/tmp/ch3full/index.html').read(); m=re.search(r'window\.__DEFAULT_MODELS=(\{.*?\});',s,re.S); d=json.loads(m.group(1))
for k in ['ch2art','env_manifest']: d.pop(k,None)
d['voice_index']='voice/voice_ch3_v001/voice_index.json'
s=s.replace(m.group(0),"document.documentElement.dataset.ch3solo='1';try{history.replaceState(null,'','#chapter-3')}catch(e){location.hash='chapter-3'}window.__DEFAULT_MODELS="+json.dumps(d,ensure_ascii=False)+';')
s=re.sub(r'<title>.*?</title>','<title>奇幻岛第三章试玩（任务 B）</title>\n<meta name="claude:search" content="奇幻岛第三章「小助手与星光湖」试玩页：夜晚湖区的 3D 儿童冒险游戏，键盘走路、换人、压泵、排座位、划船、走迷宫、传球点灯，有配音、音乐和支线。">',s,count=1,flags=re.S)
s=s.replace('</head>','<style>#startCh2,#startCh3,#qhdVer{display:none!important}</style></head>',1)
import glob
hit=0
for f in glob.glob('/tmp/ch3site/assets/*.js'):
  j=open(f).read(); k=re.sub(r'第一章，[^<`\'"]{0,40}先出发[：:]','<br><b>这一页是第三章「小助手与星光湖」的试玩：</b>正式美术、配音、音乐和支线都在里面了。',j)
  if k!=j: hit+=1; open(f,'w').write(k)
assert hit==1,hit
open('/tmp/ch3site/index.html','w').write(s)
E
