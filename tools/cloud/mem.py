import asyncio, sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--enable-precise-memory-info","--js-flags=--expose-gc"])
    pg=await b.new_page(viewport={"width":480,"height":270}); pg.set_default_timeout(900000); errs=[]; pg.on("pageerror",lambda e: errs.append(str(e)))
    await pg.goto(sys.argv[1]); await pg.evaluate("localStorage.clear()")
    await pg.wait_for_selector("#start:not([disabled])"); await pg.evaluate("document.getElementById('startCh2').click()")
    for i in range(4):
      for _ in range(300):
        if await pg.evaluate("!!(window.__qhd&&__qhd.ch2art&&__qhd.game.ch2Play)"): break
        await asyncio.sleep(1)
      await asyncio.sleep(3)
      await pg.evaluate("__qhd.ch2art=null; __qhdChapter('ch1')"); await asyncio.sleep(4)
      print(i, await pg.evaluate("(()=>{gc();gc();return +(performance.memory.usedJSHeapSize/1048576).toFixed(1)})()"), flush=True)
      await pg.evaluate("__qhdChapter('ch2')")
    print('errs',errs[:3]); await b.close()
asyncio.run(main())
