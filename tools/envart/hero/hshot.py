#!/usr/bin/env python3
"""拍各章同一样东西的新旧图：hshot.py 网址 输出目录 机位.json [只拍这几张,…]
机位.json = {"ch1": [["名字", [镜头], [看向], {"fov": 镜头角度，小 = 长焦, "who": "人的名字，有它时镜头是相对这个人的（右、上、前）", "pre": "拍前跑的 js（g = 游戏、P = 这一章）"}], …], "ch2": …}，坐标是各章自己的。"""
import asyncio,glob,json,os,sys,time
from playwright.async_api import async_playwright
URL,OUT,CJ=sys.argv[1:4]; C=json.load(open(CJ)); WANT=sys.argv[4].split(',') if len(sys.argv)>4 else None; os.makedirs(OUT,exist_ok=True)
RD={'ch1':"(()=>{let k=0;__qhd.scene.traverse(o=>{if(/terrain/.test(o.name)&&o.isMesh)k++});return k>0})()",'ch2':'__qhd.game.ch2Play?.artDone','ch3':'__qhd.game.ch3Play?.art?.ready','ch4':'__qhd.game.ch4Play?.art?.ready','ch5':'__qhd.game.ch5Play?.art?.ready'}
async def m():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path=sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'))[-1],args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--mute-audio"])
    pg=await b.new_page(viewport={"width":1280,"height":800}); pg.set_default_timeout(400000); er=[]; pg.on('pageerror',lambda e: er.append(str(e)[:300])); pg.on('console',lambda q: er.append(q.text[:700]) if q.type=='error' or '没读到' in q.text else None)
    await pg.add_init_script("window.__qhdManual=true;window.__qhdNoRender=true;window.__qhdFixedDt=1/30;"); await pg.goto(URL); await pg.wait_for_selector("#start:not([disabled])",state="attached"); await pg.evaluate("document.getElementById('start').click()"); await asyncio.sleep(1.5)
    await pg.add_style_tag(content="body>*:not(#view):not(script){visibility:hidden!important} #view{visibility:visible!important}")
    for ch,L in C.items():
      L=[c for c in L if not WANT or c[0] in WANT]
      if not L: continue
      if ch!='ch1': await pg.evaluate(f"__qhdChapter('{ch}')")
      ok=False
      for _ in range(260):
        if await pg.evaluate("(()=>{for(let i=0;i<2;i++)__qhdStep(); return !!("+RD[ch]+")})()"): ok=True; break
        await asyncio.sleep(.4)
      print(ch,'就位' if ok else '没等到',flush=True); await pg.evaluate("for(let i=0;i<40;i++)__qhdStep()")
      for n,p,l,*o in L:
        o=o[0] if o else {}; t=time.time(); r=await pg.evaluate("""([ch,p,l,o])=>{const g=__qhd.game,P=g[ch+'Play'],W0=ch==='ch1'?(x,y,z)=>({x,y,z}):(x,y,z)=>g[ch].world(x,y,z),A=o.who&&g.actors[o.who],W=A?(x,y,z)=>{const q=A.pos,s=Math.sin(A.yaw),c=Math.cos(A.yaw);return {x:q.x+c*x+s*z,y:q.y+y,z:q.z-s*x+c*z}}:W0,a=W(...p),b=W(...l); for(const q of Object.values(g.actors)){q.noTag=true;q.label&&q.label.removeFromParent()} if(ch==='ch3'){P.direct=()=>{};P.shotTo=null;P.shotK=0;P.lantern&&(P.lantern.intro=null)} if(o.pre) (new Function('g','P','W',o.pre))(g,P,W);
          for(let i=0;i<(o.steps||8);i++){__qhd.camOverride={pos:[a.x,a.y,a.z],look:[b.x,b.y,b.z]};__qhdStep()} const cm=__qhd.camera,f0=cm.fov; if(o.fov){const u=cm.updateProjectionMatrix.bind(cm); cm.updateProjectionMatrix=()=>{cm.fov=o.fov;u()}; cm.updateProjectionMatrix()} window.__qhdNoRender=false; __qhdStep(); __qhdStep(); if(o.fov){delete cm.updateProjectionMatrix; cm.fov=f0; cm.updateProjectionMatrix()} window.__qhdNoRender=true; const i=__qhd.renderer.info; return [i.render.calls,i.render.triangles,i.memory.textures]}""",[ch,p,l,o]); await pg.screenshot(path=f'{OUT}/{ch}_{n}.jpg',quality=93,type='jpeg'); print(ch,n,r,'%.1fs'%(time.time()-t),flush=True)
    print('报错',sorted(set(er))[:6]); await b.close()
asyncio.run(m())
