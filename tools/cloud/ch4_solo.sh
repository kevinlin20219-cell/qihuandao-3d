#!/bin/bash
# 第四章私有试玩页：只带第四章要用的模型，点「开始」直接进第四章。带正式美术；产物在 /tmp/ch4site
cd /home/claude/qihuandao-3d && python3 tools/cloud/lint_comment.py && VITE_CH4=1 bash tools/cloud/mk.sh /tmp/ch4full >/dev/null && rm -rf /tmp/ch4site && mkdir -p /tmp/ch4site/models && cd /tmp/ch4full && cp -rL assets audio basis /tmp/ch4site/ && cp -rL models/{tangtuan_i1,hanhan_i1,paipai_t2,magnifier_k1,youyou_c12,beibei_c13,oudi_d1,jiaxun_d1,jiashuo_d1}.wasm models/life_v1 models/grip_v001 models/ch4_env models/env_common /tmp/ch4site/models/ && mkdir -p /tmp/ch4site/voice && cp -rL voice/voice_ch4_v001 /tmp/ch4site/voice/ && rm -rf /tmp/ch4site/audio/ch2* /tmp/ch4site/audio/ch3* && rm -f /tmp/ch4site/assets/viewer-*.js
python3 - <<'E'
import re,json
s=open('/tmp/ch4full/index.html').read(); m=re.search(r'window\.__DEFAULT_MODELS=(\{.*?\});',s,re.S); d=json.loads(m.group(1))
for k in ['ch2art','ch3art','env_manifest','voice_index']: d.pop(k,None)
s=s.replace(m.group(0),"document.documentElement.dataset.ch4solo='1';try{history.replaceState(null,'','#chapter-4')}catch(e){location.hash='chapter-4'}window.__DEFAULT_MODELS="+json.dumps(d,ensure_ascii=False)+';')
s=re.sub(r'<title>.*?</title>','<title>奇幻岛第四章试玩（任务 C）</title>\n<meta name="claude:search" content="奇幻岛第四章「种子温室的秘密」的试玩页：玻璃温室里的 3D 儿童冒险游戏，键盘走路、上下两队换人、排水、种幼苗、喷嚏花弹射、钻进机器人修水管，还有种子图书馆支线。">',s,count=1,flags=re.S)
s=s.replace('</head>','<style>#startCh2,#startCh4,#qhdVer{display:none!important}</style></head>',1)
k=re.sub(r'<p>汤团、涵涵、派派走进森林[^<]*</p>','<p><b>这一页是第四章「种子温室的秘密」的试玩。</b>点按钮直接进第四章；配音、音乐和支线都在里面。</p>',s,count=1); assert k!=s,'开始卡片的文字没对上'; s=k
open('/tmp/ch4site/index.html','w').write(s)
E
