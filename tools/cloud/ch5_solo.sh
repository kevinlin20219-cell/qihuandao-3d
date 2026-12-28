#!/bin/bash
# 第五章私有试玩页：只带第五章要用的模型，点「开始」直接进第五章，带跳段按钮；产物在 /tmp/ch5site
cd /home/claude/qihuandao-3d || exit 1
# 新字还不在界面字体里：打包时临时重跑子集，打完把字体还原（公用文件，正式的由主对话合并时重跑）
if [ -d /tmp/hcqyt/package ]; then python3 tools/font/subset.py /tmp/hcqyt/package >/dev/null; trap 'git -C /home/claude/qihuandao-3d checkout -q -- src/ui2/round-400.woff2 src/ui2/round-700.woff2' EXIT; else echo '没有字体包：先 mkdir -p /tmp/hcqyt && cd /tmp/hcqyt && npm pack @chinese-fonts/hcqyt && tar xzf *.tgz'; fi
VITE_CH5=1 VITE_TRIAL=1 bash tools/cloud/mk.sh /tmp/ch5full >/dev/null && rm -rf /tmp/ch5site && mkdir -p /tmp/ch5site/models && cd /tmp/ch5full && cp -rL assets audio basis /tmp/ch5site/ && mkdir -p /tmp/ch5site/voice && { [ -d voice/voice_ch5_v001 ] && cp -rL voice/voice_ch5_v001 voice/voice_ch5s_v001 voice/voice_ch5g_v001 /tmp/ch5site/voice/ || echo '还没有配音'; } && cp -rL models/magnifier_k1.wasm models/v2 models/life_v1 models/grip_v001 models/env_common models/ch5_env /tmp/ch5site/models/ && rm -rf /tmp/ch5site/assets/viewer-*.js /tmp/ch5site/audio/ch3 /tmp/ch5site/audio/ch4
python3 - <<'E'
import re,json
s=open('/tmp/ch5full/index.html').read(); m=re.search(r'window\.__DEFAULT_MODELS=(\{.*?\});',s,re.S); d=json.loads(m.group(1))
for k in ['ch2art','ch3art','env_manifest','voice_index']: d.pop(k,None)
import os
V=os.path.exists('/tmp/ch5site/voice/voice_ch5_v001/voice_index.json')
if V: d['voice_index']='voice/voice_ch5_v001/voice_index.json'   # 只带第五章的配音
s=s.replace(m.group(0),"document.documentElement.dataset.ch5solo='1';try{history.replaceState(null,'','#chapter-5')}catch(e){location.hash='chapter-5'}window.__DEFAULT_MODELS="+json.dumps(d,ensure_ascii=False)+';')
s=re.sub(r'<title>.*?</title>','<title>奇幻岛第五章试玩</title>\n<meta name="claude:search" content="奇幻岛第五章「听见旋律的森林」的试玩页：樱花森林里的 3D 儿童冒险游戏，键盘走路、四个人换着用，听风铃找路、敲大鼓、弹石头琴、走花瓣路、一起合奏。">',s,count=1,flags=re.S)
s=s.replace('</head>','<style>#startCh2,#startCh4,#startCh5,#qhdVer,#start~.ghost{display:none!important}</style></head>',1)
import glob
hit=0
for f in glob.glob('/tmp/ch5site/assets/main-*.js'):   # 开始界面的字写在脚本里
  j=open(f).read()
  if '3D 冒险 · 八个人的奇幻岛' not in j: continue
  for a,b in (('3D 冒险 · 八个人的奇幻岛','第五章试玩 · 听见旋律的森林'),('岛中央的大树，一天比一天暗。八个好朋友来到岛上，<span style="white-space:nowrap">要点亮八片光之叶</span>。<br><b>一个人打不开的门，是留给朋友的。</b>','樱花林里的花都合着，大树也没了声音。<br><b>八个好朋友去帮它把歌找回来。</b>（还没有配音）')):
    assert j.count(a)==1,a; j=j.replace(a,b.replace('（还没有配音）','') if V else b)
  hit+=1; open(f,'w').write(j)
assert hit==1,hit
open('/tmp/ch5site/index.html','w').write(s)
E
python3 /home/claude/qihuandao-3d/tools/cloud/pack4.py /tmp/ch5site /home/claude/ch5p
