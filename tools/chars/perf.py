# 四章各进一次：人物加载、报错、绘制次数、面数、显存贴图数，新旧各一遍
import asyncio,sys
from playwright.async_api import async_playwright
FL=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio","--autoplay-policy=no-user-gesture-required"]
async def main():
  async with async_playwright() as pw:
    for ch in sys.argv[1:]:
      for ver in ('old','v2'):
        b=await pw.chromium.launch(args=FL); pg=await b.new_page(viewport=dict(width=320,height=200)); errs=[]; pg.set_default_timeout(600000)
        pg.on('pageerror',lambda e: errs.append(str(e)[:160])); pg.on('console',lambda m: errs.append(m.text[:160]) if m.type=='error' else None); pg.on('response',lambda r: errs.append(f'{r.status} {r.url[-60:]}') if r.status>=400 else None)
        await pg.add_init_script("window.__qhdManual=true; window.__qhdFixedDt=1/30;"); await pg.goto(f'http://127.0.0.1:8813/?music=0&env_manifest=&chapter={ch}'+('&chars=v2' if ver=='v2' else '')); await pg.wait_for_selector('#start:not([disabled])',state='attached'); await pg.evaluate("document.getElementById('start').click()")
        for i in range(120):
          r=await pg.evaluate("__qhd.game?[Object.keys(__qhd.game.actors),Object.keys(__qhd.models||{})]:null")
          if r and i>25 and all(k in r[1] for k in r[0]): break
          await pg.evaluate("__qhdStep()"); await asyncio.sleep(.2)
        o=await pg.evaluate("""()=>{const R=__qhd.renderer,G=__qhd.game; const q=Object.entries(G.actors).map(([k,a])=>{let t=0,m=0,tx=new Set(),by=0;a.root.traverse(o=>{if(o.isMesh&&o.geometry){m++;t+=(o.geometry.index?o.geometry.index.count:o.geometry.attributes.position.count)/3;for(const x of [].concat(o.material))for(const n of ['map','normalMap','roughnessMap','metalnessMap'])if(x[n]&&!tx.has(x[n].source)){tx.add(x[n].source);const s=x[n].image;by+=(s?.width||0)*(s?.height||0)*(x[n].isCompressedTexture?1:4)*1.33}}});return [k,m,Math.round(t),+(by/1048576).toFixed(1)]}); return {q,ch:G.chapter,tex:R.info.memory.textures}}""")
        s=o['q']; print('第',ch,'章',ver,'人物',len(s),'网格',sum(x[1] for x in s),'面',sum(x[2] for x in s),'贴图MB',round(sum(x[3] for x in s),1),'报错',errs[:4],flush=True)
        await b.close()
asyncio.run(main())
