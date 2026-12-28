import asyncio,json,subprocess
from playwright.async_api import async_playwright
async def main():
    s=subprocess.Popen(['python3','/home/claude/qihuandao-3d/tools/cloud/srv.py','8815'],cwd='/home/claude/ch5p')
    try:
        async with async_playwright() as pw:
            b=await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--autoplay-policy=no-user-gesture-required"]); pg=await b.new_page(viewport={"width":1100,"height":700}); pg.set_default_timeout(300000); E=lambda s: pg.evaluate(s); bad=[]
            pg.on('response',lambda r: bad.append((r.status,r.url)) if r.status>=400 else None); pg.on('pageerror',lambda e: bad.append(str(e)[:300])); pg.on('console',lambda m: bad.append(m.text[:300]) if m.type=='error' else None)
            await pg.goto('http://localhost:8815/'); await pg.wait_for_selector("#start:not([disabled])",state="attached"); await asyncio.sleep(1); await pg.screenshot(path='/home/claude/w/solo_a.jpg',type='jpeg',quality=85); print(await E("document.body.innerText.replace(/\\s+/g,' ').slice(0,200)"))
            await E("window.__qhdMsaaOff=true"); await pg.click('#start'); await pg.wait_for_function("__qhd.game.ch5Play?.art?.ready",polling=500); await E("window.__qhdManual=true"); await asyncio.sleep(1)
            await E("window.__qhdFixedDt=1/30;window.__qhdNoRender=true;for(let i=0;i<240;i++)__qhdStep();window.__qhdNoRender=false;__qhdStep();__qhdStep()"); await pg.screenshot(path='/home/claude/w/solo_b.jpg',type='jpeg',quality=85)
            print('预热',await E("__qhd.ch5warm"),'配音',await E("(()=>{const v=__qhdLines;return [v.asked,v.played,v.missing]})()"),'人物',await E("Object.entries(__qhd.game.actors).map(([k,a])=>k+':'+!!a.model)"),'缺声音',await E("__qhd.game.ch5Play.snd.missing")); print('出错',bad[:8]); await b.close()
    finally: s.terminate()
asyncio.run(main())
