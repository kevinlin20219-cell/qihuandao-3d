#!/usr/bin/env python3
"""各章合一私有试玩页打包：pub4.py 构建目录 输出目录 —— 只放第一到七章用得到的文件；最后把要上传的文件分批写进 输出目录.json（每批 58 MB 以内、250 个以内）。
要构建两次，开始画面只出现这一页有的章：
VITE_TRIAL=1 VITE_CH3=1 VITE_CH4=1 tools/cloud/mk.sh /tmp/bA && python3 tools/cloud/pub4.py /tmp/bA /tmp/pubA 1234
VITE_TRIAL=1 VITE_CH5=1 VITE_CH6=1 VITE_CH7=1 tools/cloud/mk.sh /tmp/bB && python3 tools/cloud/pub4.py /tmp/bB /tmp/pubB 1567"""
import sys,os,re,json,shutil
# hero_v1 只带已经接进游戏的几件；哪一章接了针叶树、灌木、樱花，就把对应的文件加进来
S,O=sys.argv[1:3]; W=sys.argv[3] if len(sys.argv)>3 else "1234567"  # 第三个参数 = 这一页放哪几章。一版最多 256 MiB，七章放不下（12-27 起分两页：1234 一页、1567 一页；第一章是底子，两页都要）
shutil.rmtree(O,ignore_errors=True); os.makedirs(O); R=os.path.dirname(os.path.abspath(__file__))+'/../envart/ch1/pub1_files.txt'
KEEP=['assets','film','audio','basis','voice']+['models/'+x for x in 'life_v1 grip_v001 ch1_env ch2_art_c12 ch3_env ch4_env ch5_env ch6_env ch7_env env_common env_common1 v2'.split()]+['models/hero_v1/'+x for x in 'hero.wasm trees.wasm hero_rock_c.webp hero_rock_n.webp hero_rock_d.webp hero_leaf.webp hero_bark.webp hero_pine.webp hero_low.webp hero_sakura.webp sakura.wasm hero_path.webp hero_turf.webp hero_grav.webp hero_water.webp hero_willow.webp hero_sprout.webp hero_birch.webp'.split()]+open(R).read().split()
F=set()
for k in KEEP:
    if os.path.isdir(f'{S}/{k}'): F|={os.path.relpath(os.path.join(r,f),S) for r,_,fs in os.walk(f'{S}/{k}',followlinks=True) for f in fs}
    elif os.path.exists(f'{S}/{k}'): F.add(k)
    else: print('没有',k)
F={f for f in F if not re.match(r'assets/viewer-',f)}
F={f for f in F if not ((m:=re.match(r'(?:audio/ch|voice/voice_ch|models/ch)(\d)',f)) and m[1] not in W and not re.match(r'voice/voice_ch(12|2)_',f))}
for k in F: os.makedirs(os.path.dirname(f'{O}/{k}'),exist_ok=True); shutil.copy(f'{S}/{k}',f'{O}/{k}')
h=open(S+'/index.html',encoding='utf-8').read()
P=[('1','幽林虹桥'),('2','激流飞筏'),('3','星湖点灯'),('4','琉璃花语'),('5','樱海和鸣'),('6','雪境寻源'),('7','万叶重光')]; N='一二三四五六七'
T='奇幻岛七章试玩' if len(W)==7 else '奇幻岛第'+N[int(W[1])-1 if W[1]!='2' else 0]+'到'+N[int(W[-1])-1]+'章试玩'
h=re.sub(r'<title>.*?</title>',lambda m:f'<title>{T}</title>\n<meta name="claude:search" content="奇幻岛 3D 儿童冒险游戏的私有试玩页：'+'、'.join(t for c,t in P if c in W)+'。统一的剪纸贴纸界面，键盘操作。">',h,count=1,flags=re.S)
m=re.search(r'window\.__DEFAULT_MODELS=(\{.*?\});',h,re.S); d=json.loads(m[1])
for c in '234567':
    if c not in W: d.pop(f'ch{c}art',None)
h=h.replace(m[1],json.dumps(d,ensure_ascii=False),1)
if '2' not in W: h=h.replace('</head>','<style>#startCh2{display:none!important}</style></head>',1)
if len(W)<7: h=h.replace('</head>','<script>window.__qhdNoCh="'+''.join(c for c in '1234567' if c not in W)+'"</script></head>',1)  # 主界面地图：这一页没有的章，岛点不了，写「在另一页」
open(O+'/index.html','w',encoding='utf-8').write(h)
L=sorted((os.path.getsize(os.path.join(r,f)),os.path.relpath(os.path.join(r,f),O)) for r,_,fs in os.walk(O) for f in fs); B=[['index.html']]; acc=[os.path.getsize(O+'/index.html')]
for a,p in sorted(L,key=lambda q:(not q[1].startswith(('assets','audio/intro','basis','models/ch1_env')),q[1])):
    if p=='index.html': continue
    if acc[-1]+a>58e6 or len(B[-1])>=250: B.append([]); acc.append(0)
    B[-1].append(p); acc[-1]+=a
json.dump(B,open(O+'.json','w'),ensure_ascii=False); print(len(L),'个文件',round(sum(a for a,_ in L)/1e6,1),'MB，最大',L[-1],'分',[(len(b),round(x/1e6,1)) for b,x in zip(B,acc)],'批')
