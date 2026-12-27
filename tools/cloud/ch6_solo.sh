#!/bin/bash
# 第六章私有试玩页：只带第六章要用的模型，点「开始」直接进第六章，带跳段按钮；产物在 /tmp/ch6site
cd /home/claude/qihuandao-3d || exit 1
# 新字还不在界面字体里：打包时临时重跑子集，打完把字体还原（公用文件，正式的由主对话合并时重跑）
if [ -d /tmp/hcqyt/package ]; then python3 tools/font/subset.py /tmp/hcqyt/package >/dev/null; trap 'git -C /home/claude/qihuandao-3d checkout -q -- src/ui2/round-400.woff2 src/ui2/round-700.woff2' EXIT; else echo '没有字体包：先 mkdir -p /tmp/hcqyt && cd /tmp/hcqyt && npm pack @chinese-fonts/hcqyt && tar xzf *.tgz'; fi
VITE_CH6=1 VITE_TRIAL=1 bash tools/cloud/mk.sh /tmp/ch6full >/dev/null && rm -rf /tmp/ch6site && mkdir -p /tmp/ch6site/models && cd /tmp/ch6full && cp -rL assets audio basis /tmp/ch6site/ && mkdir -p /tmp/ch6site/voice && { [ -d voice/voice_ch6_v001 ] && cp -rL voice/voice_ch6_v001 /tmp/ch6site/voice/ || echo '还没有配音'; } && cp -rL models/magnifier_k1.wasm models/v2 models/life_v1 models/grip_v001 models/env_common models/ch6_env /tmp/ch6site/models/ && rm -rf /tmp/ch6site/models/v2/tangtuan_row.wasm /tmp/ch6site/assets/viewer-*.js /tmp/ch6site/audio/ch3 /tmp/ch6site/audio/ch4 /tmp/ch6site/audio/ch5
mkdir -p /tmp/ch6site/models/hero_v1 && for f in hero.wasm hero_rock_c.webp hero_rock_n.webp; do cp -L /tmp/ch6full/models/hero_v1/$f /tmp/ch6site/models/hero_v1/; done   # 通用石头：第六章只用这三个文件
python3 - <<'E'
import re,json
s=open('/tmp/ch6full/index.html').read(); m=re.search(r'window\.__DEFAULT_MODELS=(\{.*?\});',s,re.S); d=json.loads(m.group(1))
for k in ['ch2art','ch3art','env_manifest','voice_index']: d.pop(k,None)
import os
V=os.path.exists('/tmp/ch6site/voice/voice_ch6_v001/voice_index.json')
if V: d['voice_index']='voice/voice_ch6_v001/voice_index.json'   # 只带第六章的配音
s=s.replace(m.group(0),"document.documentElement.dataset.ch6solo='1';try{history.replaceState(null,'','#chapter-6')}catch(e){location.hash='chapter-6'}window.__DEFAULT_MODELS="+json.dumps(d,ensure_ascii=False)+';')
s=re.sub(r'<title>.*?</title>','<title>奇幻岛第六章试玩</title>\n<meta name="claude:search" content="奇幻岛第六章「云顶双锁水源站」的试玩页：雪山上的 3D 儿童冒险游戏，键盘走路、四个人换着用，看脚印推理、从三扇冰窗想出立体水管、过风暴云桥、驾雪橇、一起打开双锁石门。">',s,count=1,flags=re.S)
s=s.replace('</head>','<style>#startCh2,#startCh4,#startCh6,#qhdVer,#start~.ghost{display:none!important}</style></head>',1)
import glob
hit=0
for f in glob.glob('/tmp/ch6site/assets/main-*.js'):   # 开始界面的字写在脚本里
  j=open(f).read()
  if '3D 冒险 · 八个人的奇幻岛' not in j: continue
  for a,b in (('3D 冒险 · 八个人的奇幻岛','第六章试玩 · 云顶双锁水源站'),('岛中央的大树，一天比一天暗。八个好朋友来到岛上，<span style="white-space:nowrap">要点亮八片光之叶</span>。<br><b>一个人打不开的门，是留给朋友的。</b>','雪山上的水，一滴也没有了。<br><b>水去哪儿了？八个好朋友一起去找。</b>')):
    assert j.count(a)==1,a; j=j.replace(a,b)
  hit+=1; open(f,'w').write(j)
assert hit==1,hit
open('/tmp/ch6site/index.html','w').write(s)
E
python3 /home/claude/qihuandao-3d/tools/cloud/pack4.py /tmp/ch6site /home/claude/ch6p
