import asyncio,glob,sys
from playwright.async_api import async_playwright
async def go():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'))[-1],args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--disable-http-cache"]); pg=await b.new_page(viewport={"width":320,"height":200}); pg.set_default_timeout(200000)
    L=[]; pg.on('console',lambda m:L.append(m.text) if m.type in('error','warning') else None); await pg.add_init_script("window.__qhdManual=true;"); await pg.goto("http://localhost:8812/?intro=0&quality=high&warm=0&music=0&voice=0"); await pg.wait_for_selector("#start:not([disabled])"); await pg.click("#start"); await asyncio.sleep(5); await pg.evaluate("__qhdStep()"); 
    for t in L:
      if 'ERROR' in t or '没对上' in t: 
        i=t.find('ERROR'); print(t[max(0,i-100):i+500].replace('\n',' | '))
    print('检查完',len(L)); await b.close()
asyncio.run(go())
