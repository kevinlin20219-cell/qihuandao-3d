#!/usr/bin/env python3
"""第三章常驻截图器（同 shotd.py）：shot3.py start URL [w h] | shotd.py eval 'js' | shotd.py shots cams.json outdir | shotd.py stats cams.json | shotd.py reload | stop
跳过第一章森林（env_manifest=），手动步进渲染，只画要看的帧。"""
import asyncio, json, sys, subprocess, time, os, base64
from playwright.async_api import async_playwright
PORT=int(os.environ.get('SPORT','9343')); URLF='/tmp/shotd_url' if PORT==9343 else f'/tmp/shotd_url_{PORT}'
FL=["--headless=new","--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio","--autoplay-policy=no-user-gesture-required",f"--remote-debugging-port={PORT}",f"--user-data-dir=/tmp/shotd_prof_{PORT}","--js-flags=--expose-gc","--hide-scrollbars"]
async def conn(pw):
  b=await pw.chromium.connect_over_cdp(f"http://127.0.0.1:{PORT}",timeout=600000); pg=b.contexts[0].pages[0]; pg.set_default_timeout(900000)
  if os.environ.get('VW'): await pg.set_viewport_size({'width':int(os.environ['VW']),'height':int(os.environ['VH'])})   # 每次重连都要重设，不然窗口会变扁
  return b,pg
SAVE=os.environ.get("SAVE","")
async def load(pg,url):
  t=time.time(); errs=[]; pg.on("pageerror",lambda e: errs.append(str(e)[:300])); pg.on("console",lambda m: errs.append(m.text[:300]) if m.type=="error" else None)
  await pg.goto(url); await pg.evaluate("localStorage.clear()")
  if SAVE: await pg.evaluate("s=>localStorage.setItem('qhd3d_save_v2',s)",SAVE)
  await pg.add_init_script("window.__qhdManual=true; window.__qhdFixedDt=1/30;"); await pg.reload(); await pg.wait_for_selector("#start:not([disabled])",state="attached"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(1.5); await pg.evaluate("__qhdChapter('ch3')")
  for _ in range(120):
    if await pg.evaluate("!!(window.__qhd&&__qhd.game.ch3Play&&(!__qhd.game.ch3Play.art||__qhd.game.ch3Play.art.ready))"): break
    await asyncio.sleep(0.5)
  await asyncio.sleep(1.5); await pg.evaluate("window.__qhdManual=true; window.__qhdFixedDt=1/30")
  await pg.add_style_tag(content="body>*:not(#view):not(script){visibility:hidden!important} #view{visibility:visible!important}") if os.environ.get("NOUI","1")=="1" else None
  print("loaded %.1fs"%(time.time()-t), "errs", errs[:5])
async def cam(pg,c):
  await pg.evaluate("""c=>{const g=__qhd.game,p=g.ch3Play,W=(x,y,z)=>g.ch3.world(x,y,z); if(c.pre) (new Function('g','p','W',c.pre))(g,p,W); const a=W(...c.p),l=W(...c.l); __qhd.camOverride={pos:[a.x,a.y,a.z],look:[l.x,l.y,l.z]}; window.__qhdNoRender=true; for(let i=0;i<(c.n_steps||2);i++) __qhdStep(); window.__qhdNoRender=false; __qhdStep(); }""",c)
async def main():
  cmd=sys.argv[1]
  if cmd=="start":
    w,h=(sys.argv[3:5]+["960","540"])[:2] if len(sys.argv)>4 else ("960","540")
    exe=None
    async with async_playwright() as pw: exe=pw.chromium.executable_path
    subprocess.run(["pkill","-f",f"remote-debugging-port={PORT}"]); time.sleep(1)
    subprocess.Popen([exe]+FL+[f"--window-size={w},{h}","about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True); time.sleep(4)
  async with async_playwright() as pw:
    if cmd=="stop": subprocess.run(["pkill","-f",f"remote-debugging-port={PORT}"]); return
    b,pg=await conn(pw)
    if cmd=="start":
      await pg.set_viewport_size({"width":int(w),"height":int(h)}); open(URLF,"w").write(sys.argv[2]); await load(pg,sys.argv[2])
    elif cmd=="reload": await load(pg,open(URLF).read() if len(sys.argv)<3 else sys.argv[2])
    elif cmd=="eval": print(json.dumps(await pg.evaluate("s=>{const g=__qhd.game,p=g.ch3Play,W=(x,y,z)=>g.ch3.world(x,y,z); return (new Function('g','p','W',s))(g,p,W)}",sys.argv[2]),ensure_ascii=False))
    elif cmd in("shots","stats"):
      cams=json.load(open(sys.argv[2])); sel=set(sys.argv[4].split(",")) if len(sys.argv)>4 else None
      tot=[]
      first=True
      for c in cams:
        if sel and c["n"] not in sel: continue
        t=time.time(); await cam(pg,c); await cam(pg,c)   # 摆两遍：上一个机位留下的灯光过渡完再拍，和游戏里看到的一样
        if first: first=False; await pg.evaluate("()=>{const w=__qhd.game.ch3Play.art?.world; for(let i=0;i<40&&(!w.probeQ||w.probeQ.length);i++) __qhdStep();}")
        if cmd=="shots":
          os.makedirs(sys.argv[3],exist_ok=True)
          d=await pg.evaluate("()=>{__qhdStep(); return __qhd.renderer.domElement.toDataURL('image/jpeg',0.92)}"); open(f"{sys.argv[3]}/{c['n']}.jpg","wb").write(base64.b64decode(d.split(",")[1]))
        if cmd=="shots": print(c["n"],await pg.evaluate("__qhd.frameStats"),"%.1fs"%(time.time()-t),flush=True); continue
        r=await pg.evaluate("""()=>{const R=__qhd.renderer,i=R.info; const ar=i.autoReset; i.autoReset=false; i.reset(); const gl=R.getContext(); const px=new Uint8Array(4); __qhdStep(); gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px); const ts=[]; for(let k=0;k<3;k++){const t=performance.now(); __qhdStep(); gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px); ts.push(performance.now()-t);} const o={calls:Math.round(i.render.calls/4),tris:Math.round(i.render.triangles/4),tex:i.memory.textures,geo:i.memory.geometries,prog:i.programs.length,ms:Math.round(Math.min(...ts))}; i.autoReset=ar; return o}""")
        print(c["n"],r,"%.1fs"%(time.time()-t),flush=True)
asyncio.run(main())
