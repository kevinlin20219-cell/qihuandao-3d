#!/usr/bin/env python3
"""用新环境跑 tests/ 里第一章原有的测试（不改测试文件）：换成本机的浏览器路径；加 NOR=1 时只跑逻辑不画面（云端没有显卡，画一帧要两三秒）。
  test1.py playthrough.py URL 其它参数…"""
import sys,os,re,glob
HERE=os.path.dirname(os.path.abspath(__file__)); T=HERE+'/../../../tests/'; f=T+sys.argv[1]; s=open(f).read()
exe=sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'))[-1]
s=re.sub(r'/opt/pw-browsers/chromium-\d+/chrome-linux\w*/(chrome|headless_shell)',exe,s)
from playwright.async_api import Browser,BrowserContext
import playwright.sync_api as S
INIT="window.__qhdNoRender=true;" if os.environ.get('NOR') else ""
def wrap(C):
  o=C.new_page
  async def np(self,**k):
    p=await o(self,**k); await p.add_init_script(INIT) if INIT else None; p.set_default_timeout(300000); return p
  C.new_page=np
wrap(Browser); wrap(BrowserContext)
def wrs(C):
  o=C.new_page
  def np(self,**k):
    p=o(self,**k); p.add_init_script(INIT) if INIT else None; p.set_default_timeout(300000); return p
  C.new_page=np
wrs(S.Browser); wrs(S.BrowserContext)
sys.argv=[f]+sys.argv[2:]; sys.path.insert(0,T); exec(compile(s,f,'exec'),{'__name__':'__main__','__file__':f})
