#!/usr/bin/env python3
"""用新环境跑 tests/ 里第一章原有的测试（不改测试文件）。
  test1.py playthrough.py URL 其它参数…
云端没有显卡，按真实时间按键会跟不上（喊口令那一步就按晚了，新旧两版都一样）。所以这里让测试按「游戏自己的时间」走：
测试里每等 t 秒，就让游戏往前走 t 秒（每步 1/30 秒），等待、超时都按游戏时间算；不画画面、不截图。REAL=1 可以改回真实时间。"""
import sys,os,re,glob,asyncio,time
HERE=os.path.dirname(os.path.abspath(__file__)); T=HERE+'/../../../tests/'; f=T+sys.argv[1]; s=open(f).read(); REAL=bool(os.environ.get('REAL'))
exe=sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'))[-1]
s=re.sub(r'/opt/pw-browsers/chromium-\d+/chrome-linux\w*/(chrome|headless_shell)',exe,s)
from playwright.async_api import Browser,BrowserContext,Page
INIT="window.__qhdNoRender=true;"+("" if REAL else "window.__qhdManual=true;window.__qhdFixedDt=1/30;"); PG=[]; CLK=[time.time()]
def wrap(C):
  o=C.new_page
  async def np(self,**k): p=await o(self,**k); await p.add_init_script(INIT); p.set_default_timeout(300000); PG.append(p); return p
  C.new_page=np
wrap(Browser); wrap(BrowserContext)
# VOICE=1：顺便查配音。结束时打印：哪些句子没有配音、哪些句子没念完就被下一句切断（游戏自己的时间）
VW="""(()=>{ const V=window.__vw={cut:[],n:0}; let last=null; const t=setInterval(()=>{ const L=window.__qhdLines; if(!L) return; clearInterval(t); const f=L.speak.bind(L), U=__qhd.game.ui, u0=U.update.bind(U); let T=0; U.update=(dt)=>{ T+=dt; u0(dt); }; L.speak=(w,x)=>{ const now=T, d=f(w,x); if(last&&now<last.end-.12) V.cut.push([last.k,+(last.end-now).toFixed(1),w+':'+x]); last=d?{k:w+':'+x,end:now+d}:null; V.n++; return d; }; },50); })();"""
if os.environ.get('VOICE'):
  INIT+=VW; _bc=Browser.close
  async def bc(self,*a,**k):
    try:
      r=await PG[-1].evaluate("()=>({说了:__vw.n,没配音:[...new Set(__qhdLines.missing)],切断:__vw.cut})"); print('配音',r['说了'],'句；没配音：',r['没配音']); [print('切断',c) for c in r['切断']]
    except Exception as e: print('配音没查成',str(e)[:200])
    return await _bc(self,*a,**k)
  Browser.close=bc
async def SLP(t):
  n=max(1,round(t*30)); ok=False
  if PG and not getattr(PG[-1],'_go',0):   # 点「开始」以后，标题淡出按真实时间走：等到游戏时间真的在走
    PG[-1]._go=1
    for _ in range(80):
      await asyncio.sleep(.5)
      try:
        if await PG[-1].evaluate("()=>{ if(!window.__qhdStep||!window.__qhd) return false; const a=__qhd.game.time; __qhdStep(); return __qhd.game.time>a }"): break
      except Exception: pass
  if PG:
    try: ok=await PG[-1].evaluate("n=>{ if(!window.__qhdStep||!window.__qhd) return false; for(let i=0;i<n;i++) __qhdStep(); return true }",n)
    except Exception: ok=False
  if not ok: await asyncio.sleep(min(t,.5))
  CLK[0]+=n/30
class TM:
  time=staticmethod(lambda:CLK[0])
# 11-01 起派伙伴、喊口令只能由涵涵发起（用户定的），原测试还是用汤团喊石门的口令，会卡在门口：这里补上先换涵涵、开门后换回来
if 'await walk_to(-1.7, 18.2, tol=0.35)' in s: s=s.replace('await walk_to(-1.7, 18.2, tol=0.35)','await press("Digit2", 0.5); await walk_to(-1.7, 18.2, tol=0.35)',1).replace('await shot("gate_open")','await shot("gate_open"); await press("Digit1", 0.5)',1)
if 'await walk_to(-24.2, -7.9, tol=0.6, run=True, timeout=70)' in s: s=s.replace('await walk_to(-24.2, -7.9, tol=0.6, run=True, timeout=70)','await walk_to(-6, -7, run=True); await walk_to(-17, -8, run=True); await walk_to(-24.2, -7.9, tol=0.6, run=True, timeout=70)',1)   # 走直线会蹭到路边的石头，按路走
s=s.replace('await walk_to(0, -40.3, tol=0.5, run=True)','await walk_to(0, -40.3, tol=0.5, run=True); await walk_to(-3.7, -41.4, tol=0.4)',1)   # 制作点早就挪到桥头木盒上了（0237/0239）
s=s.replace('__qhd.game.shout ? __qhd.game.shout.t : -1','__qhd.game.shout ? __qhd.game.shout.t : -99').replace('if t < 0','if t < -50')   # v56 起先举旗再数数，倒数从负数开始
s=s.replace('await asyncio.sleep(6.5)','await asyncio.sleep(26)')   # 苔鹿抬头、平静、让路加结尾镜头，共十几秒
s=s.replace('await shot("xray")','await shot("xray"); await press("Enter", 0.4)',1)   # 看懂机关以后先关掉说明面板（开着时不能走）
s=s.replace("!document.querySelector('#done').hidden","!document.querySelector('#done').hidden||!!document.querySelector('.qpanel.fine')")   # 结算页换成了界面标准 v1 的面板
if not REAL:
  s=s.replace('asyncio.sleep(','SLP(').replace('time.time()','TM.time()')
  async def nos(self,**k): return b''
  Page.screenshot=nos
sys.argv=[f]+sys.argv[2:]; sys.path.insert(0,T); exec(compile(s,f,'exec'),{'__name__':'__main__','__file__':f,'SLP':SLP,'TM':TM})
