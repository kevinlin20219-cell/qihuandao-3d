"""反复进出第二章 N 次，每次强制回收后看 JS 堆：应该稳定不涨（12-25 修过一次：加载幕布的 45 秒计时器拽住整章）。
用法：python3 tests/ch2_reenter_leak.py <url（带 ?intro=0&quality=low&warm=0&env_manifest=&music=0）> 5"""
import asyncio,sys
from playwright.async_api import async_playwright
U=sys.argv[1]; N=int(sys.argv[2])
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--enable-precise-memory-info","--js-flags=--expose-gc"])
    pg=await b.new_page(viewport={"width":1280,"height":760}); pg.set_default_timeout(600000); pg.on("pageerror",lambda e:print("ERR",str(e)[:200]))
    await pg.add_init_script("window.__qhdMsaaOff=true"); await pg.goto(U); await pg.wait_for_selector("#start:not([disabled])"); await pg.click("#start"); await pg.evaluate("window.__qhdManual=true;window.__qhdFixedDt=1/30"); await asyncio.sleep(3)
    S="(()=>{gc();gc();const i=__qhd.renderer.info;return [+(performance.memory.usedJSHeapSize/1048576).toFixed(1),i.memory.geometries,i.memory.textures,i.programs.length,document.querySelectorAll('*').length]})()"
    R="n=>{window.__qhdNoRender=true;for(let i=0;i<n;i++)__qhdStep();window.__qhdNoRender=false;__qhdStep()}"
    await pg.evaluate(R,5); print('ch1 起点',await pg.evaluate(S),flush=True)
    for k in range(N):
      await pg.evaluate("__qhdChapter('ch2')")
      for _ in range(200):
        if await pg.evaluate("!!__qhd.ch2art"): break
        await asyncio.sleep(.5)
      await asyncio.sleep(2); await pg.evaluate(R,60); a=await pg.evaluate(S); await pg.evaluate("__qhdChapter('ch1')"); await pg.evaluate(R,20); await asyncio.sleep(1); print(k+1,'在第二章',a,'回第一章',await pg.evaluate(S),flush=True)
    await b.close()
asyncio.run(main())
