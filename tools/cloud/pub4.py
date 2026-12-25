#!/usr/bin/env python3
"""四章合一私有试玩页打包：pub4.py 构建目录 输出目录 —— 只放四章用得到的文件；最后把要上传的文件分批写进 输出目录.json（每批 58 MB 以内、250 个以内）。
构建时要带 VITE_CH3=1 VITE_CH4=1，开始画面才有第三、四章的入口：VITE_CH3=1 VITE_CH4=1 tools/cloud/mk.sh /tmp/b4 && python3 tools/cloud/pub4.py /tmp/b4 /tmp/pub4"""
import sys,os,re,json,shutil
S,O=sys.argv[1:3]; shutil.rmtree(O,ignore_errors=True); os.makedirs(O); R=os.path.dirname(os.path.abspath(__file__))+'/../envart/ch1/pub1_files.txt'
KEEP=['assets','audio','basis','voice']+['models/'+x for x in 'life_v1 grip_v001 ch1_env ch2_art_c12 ch3_env ch4_env env_common env_common1 youyou_c12.wasm beibei_c13.wasm oudi_d1.wasm jiaxun_d1.wasm jiashuo_d1.wasm'.split()]+open(R).read().split()
F=set()
for k in KEEP:
    if os.path.isdir(f'{S}/{k}'): F|={os.path.relpath(os.path.join(r,f),S) for r,_,fs in os.walk(f'{S}/{k}',followlinks=True) for f in fs}
    elif os.path.exists(f'{S}/{k}'): F.add(k)
    else: print('没有',k)
F={f for f in F if not re.match(r'assets/viewer-',f)}
for k in F: os.makedirs(os.path.dirname(f'{O}/{k}'),exist_ok=True); shutil.copy(f'{S}/{k}',f'{O}/{k}')
h=open(S+'/index.html',encoding='utf-8').read(); h=re.sub(r'<title>.*?</title>','<title>奇幻岛四章合一试玩（新界面）</title>\n<meta name="claude:search" content="奇幻岛 3D 儿童冒险游戏的私有试玩页，四章都在里面：石门和吊桥、木筏和石龟、星光湖和灯塔、种子温室。统一的剪纸贴纸界面，键盘操作。">',h,count=1,flags=re.S); open(O+'/index.html','w',encoding='utf-8').write(h)
L=sorted((os.path.getsize(os.path.join(r,f)),os.path.relpath(os.path.join(r,f),O)) for r,_,fs in os.walk(O) for f in fs); B=[['index.html']]; acc=[os.path.getsize(O+'/index.html')]
for a,p in sorted(L,key=lambda q:(not q[1].startswith(('assets','audio/intro','basis','models/ch1_env')),q[1])):
    if p=='index.html': continue
    if acc[-1]+a>58e6 or len(B[-1])>=250: B.append([]); acc.append(0)
    B[-1].append(p); acc[-1]+=a
json.dump(B,open(O+'.json','w'),ensure_ascii=False); print(len(L),'个文件',round(sum(a for a,_ in L)/1e6,1),'MB，最大',L[-1],'分',[(len(b),round(x/1e6,1)) for b,x in zip(B,acc)],'批')
