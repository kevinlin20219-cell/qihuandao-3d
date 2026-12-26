import asyncio,glob,sys,psutil,json
from playwright.async_api import async_playwright
def rss():
  d={}
  for p in psutil.process_iter(['cmdline','memory_info']):
    c=' '.join(p.info['cmdline'] or [])
    if 'mem_prof' in c or 'pw-browsers' in c:
      t=next((x[7:] for x in c.split() if x.startswith('--type=')),'main'); d[t]=d.get(t,0)+p.info['memory_info'].rss/1048576
  return {k:round(v) for k,v in d.items() if k in('renderer','gpu-process')}
async def go(m):
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'))[-1],args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--enable-precise-memory-info","--js-flags=--expose-gc"])
    pg=await b.new_page(viewport={"width":960,"height":540}); pg.set_default_timeout(300000); await pg.add_init_script("window.__qhdManual=true;window.__qhdFixedDt=1/30;"); by=[0]
    pg.on('response',lambda r: None)
    await pg.goto(f"http://localhost:8812/?intro=0&quality=high&warm=0&music=0&voice=0&ch1env={m}"); await pg.wait_for_selector("#start:not([disabled])"); await pg.click("#start"); await asyncio.sleep(6)
    J="""()=>{ const Q=__qhd,g=Q.game,V=g.leader.pos.constructor; const P=[[0,0,24],[0,0,2],[-15,0,-6],[0,1.5,-30],[0,1.5,-44],[0,1.5,-80]]; for(const p of P){ g.leader.teleport(new V(...p),0); Q.cam.target.copy(g.leader.pos); for(const y of [0,1.57,3.14,4.7]){ Q.cam.yaw=y; window.__qhdNoRender=true; for(let i=0;i<4;i++)__qhdStep(); window.__qhdNoRender=false; __qhdStep(); } } if(window.gc) gc(); const i=Q.renderer.info.memory; return {tex:i.textures,geo:i.geometries,heap:Math.round(performance.memory.usedJSHeapSize/1048576),net:Math.round(performance.getEntriesByType('resource').reduce((a,r)=>a+(r.decodedBodySize||0),0)/1048576)} }"""
    for k in range(int(sys.argv[2])): r=await pg.evaluate(J); print(m,'第',k+1,'圈',r,rss(),flush=True)
    await b.close()
asyncio.run(go(sys.argv[1]))
