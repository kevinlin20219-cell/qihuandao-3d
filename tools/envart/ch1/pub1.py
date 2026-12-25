#!/usr/bin/env python3
"""第一章私有试玩页打包：pub1.py 构建目录(/tmp/b1) 输出目录 —— 只放第一章用得到的文件，默认新画面，页面上加「帧率和跳段」按钮。
只改输出目录里的 index.html，不动 site/ 和公用代码。最后打印 publish_files 要的清单（每次最多 60 MB）。"""
import sys,os,re,json,shutil
S,O=sys.argv[1:3]; shutil.rmtree(O,ignore_errors=True); os.makedirs(O)
HERE=os.path.dirname(os.path.abspath(__file__))
KEEP=['assets','audio/intro','basis','models/life_v1','models/grip_v001','models/ch1_env','models/env_common']+open(HERE+'/pub1_files.txt').read().split()   # pub1_files.txt：新画面从头通关实测请求过的模型和配音
F=set()
for k in KEEP: F|={os.path.relpath(os.path.join(r,f),S) for r,_,fs in os.walk(f'{S}/{k}') for f in fs} if os.path.isdir(f'{S}/{k}') else {k}
for k in F: os.makedirs(os.path.dirname(f'{O}/{k}'),exist_ok=True); shutil.copy(f'{S}/{k}',f'{O}/{k}')
v=O+'/voice/voice_v005/voice_index.json'; q=json.load(open(v,encoding='utf-8')); n=next(i for i,x in enumerate(q['packs']) if 'ch2' in x); assert not any('ch1' in x for x in q['packs'][n:]); q['packs']=q['packs'][:n]; q['lines']={a:b for a,b in q['lines'].items() if b[0]<n}; json.dump(q,open(v,'w',encoding='utf-8'),ensure_ascii=False)   # 不带第二章配音
h=open(S+'/index.html',encoding='utf-8').read(); m=re.search(r'window\.__DEFAULT_MODELS=(\{.*?\});</script>',h,re.S); d=json.loads(m.group(1))
for k in('youyou','beibei','ch2art'): d.pop(k,None)
d['ch1env']='new'; h=h[:m.start(1)]+json.dumps(d,ensure_ascii=False)+h[m.end(1):]
h=re.sub(r'<title>.*?</title>','<title>奇幻岛第一章试玩（任务 A）</title>\n<meta name="claude:search" content="奇幻岛第一章的私有试玩页，可以在浏览器里直接玩的三维儿童冒险解谜游戏。带三个孩子走过石门、林间空地、藤门、巨石坡、吊桥和鹿林。午后金色阳光的森林画面，可以显示帧率、跳到几个地点。">',h,count=1,flags=re.S)
BAR='''<style>
#startCh2{display:none!important}
#t1{position:fixed;right:16px;bottom:16px;z-index:98;display:none;gap:8px;flex-wrap:wrap;justify-content:flex-end;max-width:calc(100vw - 32px)}
#t1 button{min-height:44px;padding:9px 16px;border-radius:12px;border:1.5px solid #c8a872;background:#fbf3df;color:#3b2c1c;font:600 15px/1.4 var(--font);cursor:pointer;box-shadow:0 4px 12px rgba(40,25,10,.35)}
#t1 button:hover{background:#fff8e6}#t1 button:focus-visible{outline:3px solid #e2b45a;outline-offset:2px}
body>div[style*="top: 28px"]{gap:8px!important}body>div[style*="top: 28px"] button{color:#3b2c1c!important;font:600 14px/1.4 var(--font)!important;padding:8px 12px!important;min-height:36px}
body>div[style*="top: 28px"] button:first-child{display:none}
#t1err{position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);z-index:120;max-width:min(420px,calc(100vw - 40px));padding:22px 24px;border-radius:14px;border:1.5px solid #c8a872;background:#fbf3df;color:#3b2c1c;font:16px/1.6 var(--font);text-align:center}
#t1err button{min-height:44px;margin-top:12px;padding:9px 20px;border:0;border-radius:12px;background:#2f5a3e;color:#fff;font:600 16px/1.4 var(--font);cursor:pointer}
</style>
<div id="t1"><button id="t1fps">显示帧率和跳段</button></div>
<div id="t1err" hidden>新画面没有加载成功，可能是网络断了一下。<br><button id="t1re">重新加载</button></div>
<script>{
const $=(i)=>document.getElementById(i),bar=$('t1'),fps=$('t1fps'),put=Storage.prototype.setItem; let shown=false;
Storage.prototype.setItem=function(k,v){if(k==='qhd_ch1env'){$('t1err').hidden=false;throw new Error('新画面加载失败')}return put.call(this,k,v)}; // 这一页没有旧画面，不退回旧版
$('t1re').onclick=()=>location.reload();
fps.onclick=()=>{dispatchEvent(new KeyboardEvent('keydown',{code:'F3',key:'F3',bubbles:true,cancelable:true}));shown=!shown;fps.textContent=shown?'收起帧率和跳段':'显示帧率和跳段';fps.blur()};
const vis=(e)=>!!e&&!e.hidden&&e.getClientRects().length>0;
setInterval(()=>{const on=vis($('title'))||vis($('pause'))||vis($('done'));bar.style.display=on?'flex':'none'},250);
}</script>
'''
i=h.rindex('</body>'); h=h[:i]+BAR+h[i:]; open(O+'/index.html','w',encoding='utf-8').write(h)
L=sorted((os.path.getsize(os.path.join(r,f)),os.path.relpath(os.path.join(r,f),O)) for r,_,fs in os.walk(O) for f in fs)
T=sum(a for a,_ in L); B=[[('index.html')]]; acc=[os.path.getsize(O+'/index.html')]
for a,p in sorted(L,key=lambda q:(not q[1].startswith(('assets','audio','basis','models/ch1_env')),q[1])):
  if p=='index.html': continue
  if acc[-1]+a>58e6 or len(B[-1])>=250: B.append([]); acc.append(0)
  B[-1].append(p); acc[-1]+=a
json.dump(B,open(O+'.json','w'),ensure_ascii=False); print(len(L),'个文件',round(T/1e6,1),'MB，最大',L[-1],'分',[(len(b),round(x/1e6,1)) for b,x in zip(B,acc)],'批')
