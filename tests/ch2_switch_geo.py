# 第二章和别的章来回切，专门把镜头对准笔记石和古碑（没画过的模型不算进几何数）。用法：python3 tests/ch2_switch_geo.py 5 ch3,ch4（先在 8812 起服务）
import asyncio,sys,time
from playwright.async_api import async_playwright
N=int(sys.argv[1]); CH=sys.argv[2].split(',')
S="()=>{const i=__qhd.renderer.info;return [i.memory.geometries,i.memory.textures,__qhd.ph.world.colliders.len()]}"
R="n=>{for(let i=0;i<n;i++)__qhdStep()}"
CAM="(p)=>{const Q=__qhd;Q.camOverride={pos:[3000+p[0],p[1],p[2]],look:[3000+p[3],p[4],p[5]]};}"
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=await b.new_page(viewport={"width":320,"height":200}); pg.set_default_timeout(400000); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:200])); t=time.time()
    await pg.goto('http://127.0.0.1:8812/?intro=0&light=0'); await pg.wait_for_selector("#start:not([disabled])",state="attached"); await pg.evaluate("localStorage.clear();document.getElementById('start').click()"); await asyncio.sleep(2); await pg.evaluate("window.__qhdManual=true")
    print('进入',round(time.time()-t),flush=True)
    for k in range(N):
      out=[]; seen=0
      for c in ['ch2']+CH:
        await pg.evaluate("c=>{delete __qhd.camOverride;window.__qhdNoRender=true;__qhdChapter(c)}",c)
        for _ in range(60):
          if c!='ch2' or await pg.evaluate("!!__qhd.ch2art"): break
          await asyncio.sleep(.5)
        await asyncio.sleep(6); await pg.evaluate(R,20); await pg.evaluate("window.__qhdNoRender=false")
        if c=='ch2':
          for v in ([13.5,2.4,-29.8,10.5,.8,-33],[37,1.8,67.2,37.9,.6,70.6]): await pg.evaluate(CAM,v); await pg.evaluate(R,2)
          seen=await pg.evaluate("()=>{let n=0;__qhd.scene.traverse(o=>{if(o.name==='ch2x_note_grass')n++});return n}")
        else: await pg.evaluate(R,2)
        out.append((c,await pg.evaluate(S)))
      print(k+1,'草',seen,out,round(time.time()-t),flush=True)
    print('报错',errs); await b.close()
asyncio.run(main())
