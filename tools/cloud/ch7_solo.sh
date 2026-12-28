#!/bin/bash
# 第七章私有试玩页：只带第七章要用的模型（含正式美术 models/ch7_env），点「开始」直接进第七章，带跳段按钮；产物在 /tmp/ch7site
cd /home/claude/qihuandao-3d || exit 1
# 新字还不在界面字体里：打包时临时重跑子集，打完把字体还原（公用文件，正式的由主对话合并时重跑）
if [ -d /tmp/hcqyt/package ]; then python3 tools/font/subset.py /tmp/hcqyt/package >/dev/null; trap 'git -C /home/claude/qihuandao-3d checkout -q -- src/ui2/round-400.woff2 src/ui2/round-700.woff2' EXIT; else echo '没有字体包：先 mkdir -p /tmp/hcqyt && cd /tmp/hcqyt && npm pack @chinese-fonts/hcqyt && tar xzf *.tgz'; fi
VITE_CH7=1 VITE_TRIAL=1 bash tools/cloud/mk.sh /tmp/ch7soloB >/dev/null && rm -rf /tmp/ch7site && mkdir -p /tmp/ch7site/models && cd /tmp/ch7soloB && cp -rL assets audio basis /tmp/ch7site/ && rm -rf /tmp/ch7site/audio/ch[1-6] && mkdir -p /tmp/ch7site/voice && cp -rL voice/voice_ch7_v001 /tmp/ch7site/voice/ && cp -rL models/magnifier_k1.wasm models/v2 models/life_v1 models/grip_v001 models/env_common models/ch7_env /tmp/ch7site/models/ && mkdir -p /tmp/ch7site/models/hero_v1 && cp -L models/hero_v1/hero_{rock_c,rock_n,rock_d,leaf,pine,low,bark}.webp /tmp/ch7site/models/hero_v1/ && rm -rf /tmp/ch7site/models/v2/tangtuan_row.wasm /tmp/ch7site/assets/viewer-*.js /tmp/ch7site/audio/ch3 /tmp/ch7site/audio/ch4 /tmp/ch7site/audio/ch5
python3 - <<'E'
import re,json
s=open('/tmp/ch7soloB/index.html').read(); m=re.search(r'window\.__DEFAULT_MODELS=(\{.*?\});',s,re.S); d=json.loads(m.group(1))
for k in ['ch2art','ch3art','env_manifest']: d.pop(k,None)
d['voice_index']='voice/voice_ch7_v001/voice_index.json'   # 只带第七章的配音
s=s.replace(m.group(0),"document.documentElement.dataset.ch7solo='1';try{history.replaceState(null,'','#chapter-7')}catch(e){location.hash='chapter-7'}window.__DEFAULT_MODELS="+json.dumps(d,ensure_ascii=False)+';')
s=re.sub(r'<title>.*?</title>','<title>奇幻岛第七章试玩</title>\n<meta name="claude:search" content="奇幻岛第七章「不同的本领，点亮奇幻岛」的试玩页：八个孩子分在四座飘在天上的小岛，互相送东西，种下幼苗，一起把大树拉回来。">',s,count=1,flags=re.S)
s=s.replace('</head>','<style>#startCh2,#startCh3,#startCh4,#startCh7,#qhdVer,#start~.ghost{display:none!important}</style></head>',1)
import glob
hit=0
for f in glob.glob('/tmp/ch7site/assets/main-*.js'):   # 开始界面的字写在脚本里
  j=open(f).read()
  if '3D 冒险 · 八个人的奇幻岛' not in j: continue
  for a,b in (('3D 冒险 · 八个人的奇幻岛','第七章试玩 · 不同的本领，点亮奇幻岛'),('岛中央的大树，一天比一天暗。八个好朋友来到岛上，<span style="white-space:nowrap">要点亮八片光之叶</span>。<br><b>一个人打不开的门，是留给朋友的。</b>','岛中央的大树，飘到天上去了。<br><b>记得打开声音，也可以戴上耳机。</b>')):
    assert j.count(a)==1,a; j=j.replace(a,b)
  hit+=1; open(f,'w').write(j)
assert hit==1,hit
open('/tmp/ch7site/index.html','w').write(s)
E
python3 /home/claude/qihuandao-3d/tools/cloud/pack4.py /tmp/ch7site /home/claude/ch7p
