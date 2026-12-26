#!/usr/bin/env python3
"""第三章的内存：开一局，把 19 个评审机位绕三圈，每圈报一次显存进程、网页内存、贴图和模型数。
  mem3.py [圈数=3] [网址]    8812 开着；跑之前先 shot3.py stop"""
import asyncio,glob,json,os,sys,psutil
from playwright.async_api import async_playwright
H=os.path.dirname(os.path.abspath(__file__)); C=json.load(open(H+'/../cams_review.json')); N=int(sys.argv[1]) if len(sys.argv)>1 else 3; URL=sys.argv[2] if len(sys.argv)>2 else 'http://localhost:8812/?intro=0&quality=high&warm=0&music=0&voice=0&env_manifest='
def rss():
  d={}
  for p in psutil.process_iter(['cmdline','memory_info']):
    c=' '.join(p.info['cmdline'] or [])
    if 'pw-browsers' in c or 'ms-playwright' in c: t=next((x[7:] for x in c.split() if x.startswith('--type=')),'main'); d[t]=d.get(t,0)+p.info['memory_info'].rss/1048576
  return {k:round(v) for k,v in d.items() if k in('renderer','gpu-process')}
CAM="""c=>{const g=__qhd.game,p=g.ch3Play,W=(x,y,z)=>g.ch3.world(x,y,z); if(c.pre) (new Function('g','p','W',c.pre))(g,p,W); const a=W(...c.p),l=W(...c.l); __qhd.camOverride={pos:[a.x,a.y,a.z],look:[l.x,l.y,l.z]}; window.__qhdNoRender=true; for(let i=0;i<(c.n_steps||2);i++) __qhdStep(); window.__qhdNoRender=false; __qhdStep(); }"""
async def m():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'))[-1],args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--enable-precise-memory-info","--js-flags=--expose-gc"])
    pg=await b.new_page(viewport={"width":960,"height":600}); pg.set_default_timeout(600000); er=[]; pg.on('pageerror',lambda e: er.append(str(e)[:200])); await pg.add_init_script("window.__qhdManual=true;window.__qhdFixedDt=1/30;")
    await pg.goto(URL); await pg.wait_for_selector("#start:not([disabled])",state="attached"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(1.5); await pg.evaluate("__qhdChapter('ch3')")
    for _ in range(160):
      if await pg.evaluate("!!(window.__qhd&&__qhd.game.ch3Play&&(!__qhd.game.ch3Play.art||__qhd.game.ch3Play.art.ready))"): break
      await asyncio.sleep(.5)
    for k in range(N):
      for c in C: await pg.evaluate(CAM,c)
      r=await pg.evaluate("async()=>{for(let i=0;i<3;i++){gc();await new Promise(r=>setTimeout(r,150))} const i=__qhd.renderer.info.memory; return {tex:i.textures,geo:i.geometries,heap:Math.round(performance.memory.usedJSHeapSize/1048576),net:+(performance.getEntriesByType('resource').reduce((a,r)=>a+(r.decodedBodySize||0),0)/1048576).toFixed(1)}}"); print('第',k+1,'圈',r,rss(),flush=True)
    print('报错',er[:3]); await b.close()
asyncio.run(m())
